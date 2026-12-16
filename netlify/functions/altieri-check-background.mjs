/* Did the traveller we sent to Altieri actually book?
 *
 * The booking page (/book/altieri, /es/reservar/altieri) calls this when someone taps "Book your tour":
 *   POST /api/altieri-check  { slot: "2026-12-18 14:00:00", people: 2, email, page, lang }
 * Altieri's system can't tell us who booked, but its public calendar shows how many seats each tour has left.
 * So: read the seats now, read them again after 5 minutes and after 14, and compare.
 *   seats fell by exactly the group's size -> "booked" (very likely them; someone else could book the same slot)
 *   seats fell by another number, or the slot vanished close to the tour (Altieri stops taking bookings) -> "unsure"
 *   the calendar could not be read -> "check failed"
 *   no change -> not booked; nothing is saved, only logged
 * Results go to the Netlify form "altieri-booked" (Netlify -> Forms), declared on the booking page.
 * Background function (the -background file name is what makes it one): Netlify answers the browser at once and lets this run for 15 minutes at most, hence 14.
 */
const WAITS = [5, 14]; // minutes after the tap
const SOON_HOURS = 48; // a slot that disappears this close to the tour may just have closed

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/* seats left for a slot, straight from Altieri (a unique query skips the CDN's 2-minute copy); 0 = full or closed */
async function seatsLeft(origin, slot) {
  const r = await fetch(`${origin}/api/altieri-slots?fresh=${crypto.randomUUID()}`, { signal: AbortSignal.timeout(25000) });
  if (!r.ok) throw new Error(`calendar answered ${r.status}`);
  const { days } = await r.json();
  return (days[slot.slice(0, 10)] || []).find((s) => s.t === slot)?.seats ?? 0;
}

/* Panama is UTC-5 all year */
const hoursUntil = (slot, now) => (Date.parse(slot.replace(" ", "T") + "-05:00") - now) / 36e5;

export function verdict(before, after, people, hoursToTour) {
  const taken = before - after;
  if (taken <= 0) return null;
  if (taken !== people) return "unsure";
  return after === 0 && hoursToTour < SOON_HOURS ? "unsure" : "booked";
}

export async function check(b, origin, { wait = sleep, now = Date.now } = {}) {
  const start = now();
  let before = null, after = null, result = null, minutes = 0;
  try {
    before = await seatsLeft(origin, b.slot);
  } catch (e) {
    console.error("altieri-check, first read:", e);
  }
  if (before === 0) return console.log("altieri-check: not an open slot, ignored", b.slot);
  if (before !== null) {
    for (minutes of WAITS) {
      await wait(Math.max(0, start + minutes * 60000 - now()));
      try {
        after = await seatsLeft(origin, b.slot);
      } catch (e) {
        console.error(`altieri-check, ${minutes} min:`, e);
        after = null;
        continue;
      }
      result = verdict(before, after, b.people, hoursUntil(b.slot, now()));
      if (result === "booked") break;
    }
  }
  if (after === null && !result) result = "check failed";
  console.log("altieri-check:", b.slot, `${b.people} people, seats ${before} -> ${after}:`, result || "not booked");
  if (!result) return;
  const form = { "form-name": "altieri-booked", result, email: b.email, slot: b.slot, people: b.people, seats_before: before ?? "", seats_after: after ?? "", minutes, lang: b.lang, page: b.page };
  const r = await fetch(`${origin}/`, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams(form) });
  if (!r.ok) console.error("altieri-check: result not saved,", r.status, JSON.stringify({ ...form, email: "" }));
}

/* only well-formed requests coming from our own pages */
export async function parse(req) {
  const origin = new URL(req.url).origin;
  if (req.method !== "POST" || req.headers.get("origin") !== origin) return null;
  const j = await req.json().catch(() => null);
  if (!j || !/^\d{4}-\d\d-\d\d \d\d:\d\d:00$/.test(j.slot) || !(Number.isInteger(j.people) && j.people >= 1 && j.people <= 5)) return null;
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(j.email) || j.email.length > 200) return null;
  return { slot: j.slot, people: j.people, email: j.email, page: String(j.page || "").slice(0, 200), lang: j.lang === "es" ? "es" : "en" };
}

export default async (req) => {
  try {
    const b = await parse(req);
    if (b) await check(b, new URL(req.url).origin);
  } catch (e) {
    console.error("altieri-check:", e); // swallowed on purpose: an error would make Netlify run the whole check again
  }
};

export const config = { path: "/api/altieri-check" };
