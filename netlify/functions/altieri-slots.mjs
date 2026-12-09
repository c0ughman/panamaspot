/* Open times for Altieri's Geney Boy Deluxe tour, read live from their own booking calendar.
 *
 * GET /api/altieri-slots ->
 *   { fetched_at, max: 5, days: { "2026-12-10": [ { t: "2026-12-10 10:00:00", label: "10:00 AM", seats: 5, q: "date_time=..." } ] } }
 *
 * Altieri books through Odoo 17 Appointments. Their public calendar page
 *   https://www.altiericoffee.com/appointment/1?resource_selected_id=3&asked_capacity=N
 * renders one div.o_slot_button per open day, with data-slot-date and data-available-slots (JSON). With
 * asked_capacity=N it lists only the times that still have room for N people, but every slot always reports
 * the vehicle's total capacity (5), never the seats left. So we ask for N = 1..5 and a slot's seats left is
 * the largest N it still shows up for (checked 2026-12-09: Dec 27 2 PM showed for 1-3 people, not 4-5).
 * Odoo already drops closed days (Wednesdays), past times and anything inside its booking notice.
 *
 * q is Odoo's own url_parameters for the slot. The booking page sends the traveller to
 *   https://www.altiericoffee.com/appointment/1/info?{q}&resource_selected_id=3&asked_capacity={people}
 * which is Odoo's Details step with day, time and people filled in. Odoo checks the slot again there.
 * That is the same link Altieri's own calendar builds when a time is clicked; without resource_selected_id
 * Odoo shows a generic form that skips the tour's own questions (adults / minors).
 * All five tours share appointment type 1 and its single 1.5 h duration; resource 3 is what makes it the Deluxe.
 *
 * Browsers can't read altiericoffee.com directly (no CORS), hence this function. Netlify's CDN keeps the
 * answer for 2 minutes so a busy guide doesn't send Altieri five requests per visitor.
 */
const BASE = "https://www.altiericoffee.com";
const TYPE = 1; // appointment type: the tours calendar
const RESOURCE = 3; // "Geney Boy Deluxe"
const MAX = 5; // Odoo's max_capacity for this resource

const ENT = { quot: '"', amp: "&", lt: "<", gt: ">", apos: "'" };
const unescape = (s) =>
  s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) =>
    e[0] === "#" ? String.fromCodePoint(e[1] === "x" || e[1] === "X" ? parseInt(e.slice(2), 16) : +e.slice(1)) : (ENT[e] ?? m));

async function slotsFor(n) {
  const url = `${BASE}/appointment/${TYPE}?resource_selected_id=${RESOURCE}&asked_capacity=${n}`;
  const r = await fetch(url, {
    headers: { "User-Agent": "Mozilla/5.0 (compatible; booking-calendar-reader)", "Accept-Language": "en-US,en" },
    signal: AbortSignal.timeout(9000),
  });
  if (!r.ok) throw new Error(`Altieri calendar answered ${r.status} for ${n} people`);
  const html = await r.text();
  const tags = html.match(/<div[^>]*\bo_slot_button\b[^>]*>/g) || [];
  if (n === 1 && !tags.length) throw new Error("no day cells found: has Altieri's calendar page changed?");
  const out = new Map();
  for (const tag of tags) {
    const day = /data-slot-date="([^"]+)"/.exec(tag);
    const raw = /data-available-slots="([^"]*)"/.exec(tag);
    if (!day || !raw) continue;
    for (const s of JSON.parse(unescape(raw[1]))) {
      if (!(s.available_resources || []).some((x) => x.id === RESOURCE)) continue;
      if (!/^[\w%=&.+-]+$/.test(s.url_parameters || "")) continue; // only Odoo's plain query string goes into our redirect
      out.set(s.datetime, { day: day[1], t: s.datetime, label: s.hours, q: s.url_parameters });
    }
  }
  return out;
}

export default async () => {
  try {
    const runs = await Promise.all(Array.from({ length: MAX }, (_, i) => slotsFor(i + 1)));
    const days = {};
    for (const [t, s] of runs[0]) {
      let seats = 1;
      while (seats < MAX && runs[seats].has(t)) seats++;
      (days[s.day] ||= []).push({ t, label: s.label, seats, q: s.q });
    }
    for (const d of Object.values(days)) d.sort((a, b) => a.t.localeCompare(b.t));
    return new Response(JSON.stringify({ fetched_at: new Date().toISOString(), max: MAX, days }), {
        headers: {
          "Content-Type": "application/json; charset=utf-8",
          "Cache-Control": "public, max-age=0, must-revalidate",
          "Netlify-CDN-Cache-Control": "public, durable, max-age=120, stale-while-revalidate=300",
        },
      });
  } catch (e) {
    console.error("altieri-slots:", e);
    return new Response(JSON.stringify({ error: "calendar_unavailable" }), {
      status: 502,
      headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
    });
  }
};

export const config = { path: "/api/altieri-slots" };
