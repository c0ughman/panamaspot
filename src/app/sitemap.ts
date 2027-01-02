import type { MetadataRoute } from "next";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { siteConfig } from "@/lib/site-config";
import { pageImages } from "./page-images";

export const dynamic = "force-static";

/**
 * XML-escape a URL before it goes into the sitemap.
 *
 * Next interpolates these values raw — in
 * next/dist/.../metadata/resolve-route-data.js the line is literally
 * `<image:loc>${image}</image:loc>` with no escaping anywhere in the file — so
 * any `&` in a URL produces malformed XML. Our Pexels heroes carry
 * `?auto=compress&cs=tinysrgb&w=…`, which put 212 bare ampersands in the
 * sitemap and made Search Console reject the whole file ("unable to read your
 * Sitemap … Line 54"). An XML parser stops at the first one.
 *
 * Escaping here rather than in page-images.ts keeps that file clean data; this
 * is the only place it is rendered as XML.
 */
const xmlSafe = (u: string) =>
  u
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");

const safeImages = (urls: readonly string[] | undefined) =>
  urls?.map(xmlSafe);

/**
 * lastmod = the page's own article:modified_time (2026-11 SEO pass).
 *
 * The dates below were typed by hand per batch and drifted: 72 guides told Google they were older
 * than the date on the page itself, and the homepages used the build time, so every deploy claimed
 * a change. Google stops trusting lastmod that is wrong that often. Each guide's date now comes from
 * its own <meta property="article:modified_time">; pages without one (hubs, homepages) keep the
 * date set here. Bump HOME_UPDATED / hubsLastMod only when their content really changes.
 */
const HOME_UPDATED = new Date("2026-11-08");
const TRUST_UPDATED = new Date("2026-11-08"); // bump when About/Contact/Privacy really change
function pageModified(url: string): Date | undefined {
  const path = url.slice(siteConfig.url.length).replace(/^\//, "");
  if (!path) return undefined;
  try {
    const html = readFileSync(join(process.cwd(), "public", `${path}.html`), "utf8");
    const m =
      html.match(/<meta[^>]*property="article:modified_time"[^>]*content="([^"]+)"/) ??
      html.match(/<meta[^>]*content="([^"]+)"[^>]*property="article:modified_time"/);
    const d = m ? new Date(m[1]) : undefined;
    return d && !Number.isNaN(d.getTime()) ? d : undefined;
  } catch {
    return undefined;
  }
}

export default function sitemap(): MetadataRoute.Sitemap {
  return entries().map((e) => ({ ...e, lastModified: pageModified(e.url) ?? e.lastModified }));
}

function entries(): MetadataRoute.Sitemap {
  const now = HOME_UPDATED;
  // The two homepages are language equivalents → declare them as hreflang
  // alternates of each other so Google serves the right one per market.
  const homeAlternates = {
    languages: {
      en: siteConfig.url,
      es: `${siteConfig.url}/es`,
      "x-default": siteConfig.url,
    },
  };

  // The 2026-07 batch of guide pages (image + SEO refresh). `hero` is the
  // width-capped LCP image, surfaced as an <image:image> entry for image SEO.
  // `pair` sets reciprocal hreflang alternates for the true EN↔ES translations;
  // single-language guides list only themselves (self + x-default).
  const guidesLastMod = new Date("2026-07-20");
  const guide = (
    path: string,
    hero: string,
    pair?: { en: string; es: string },
  ): MetadataRoute.Sitemap[number] => ({
    url: `${siteConfig.url}/${path}`,
    lastModified: guidesLastMod,
    changeFrequency: "monthly",
    priority: 0.8,
    // hero first, then the rest of the page's images (Google Images
    // indexes what the sitemap declares, and these pages carry 7-12 each)
    images: safeImages(pageImages[`/${path}`]) ?? [xmlSafe(hero)],
    ...(pair
      ? {
          alternates: {
            languages: {
              en: `${siteConfig.url}/${pair.en}`,
              es: `${siteConfig.url}/${pair.es}`,
              "x-default": `${siteConfig.url}/${pair.en}`,
            },
          },
        }
      : {}),
  });

  // The 2026-09 batch of 36 generated guides. Same shape as `guide`, its own
  // lastModified so the older batch is not falsely re-dated.
  const sepLastMod = new Date("2026-09-04");
  // The twelve Boquete guides were reworked on 2026-09-10 — new photography,
  // captions, alt text, credits blocks and interlinking. Dating them 09-04
  // alongside the untouched half of the batch understates the change and gives
  // crawlers no reason to come back for it.
  const boqueteLastMod = new Date("2026-09-10");
  const REWORKED = new Set([
    "articles/best-time-to-visit-boquete",
    "articles/boquete-bike-rental",
    "articles/boquete-cycling-routes",
    "articles/boquete-hot-springs-caldera-vs-los-pozos",
    "articles/panama-city-to-boquete",
    "articles/quetzal-season-boquete-when-where-to-see-resplendent-quetzal",
    "articles/where-to-stay-in-boquete",
    "es/articles/boquete-con-ninos-guia-familiar",
    "es/articles/cuanto-cuesta-boquete-presupuesto-semana",
    "es/articles/el-volcan-baru-esta-activo",
    "es/articles/feria-de-las-flores-y-del-cafe-boquete",
    "es/articles/mi-jardin-es-su-jardin-boquete",
  ]);
  const sepGuide = (
    path: string,
    hero: string,
    pair?: { en: string; es: string },
  ): MetadataRoute.Sitemap[number] => ({
    ...guide(path, hero, pair),
    lastModified: REWORKED.has(path) ? boqueteLastMod : sepLastMod,
  });

  // Destination hubs — curated indexes of a whole cluster. Higher priority than
  // an individual guide because they are the entry point Google should prefer.
  const hubsLastMod = new Date("2026-11-07"); // rebuilt with new content at the 2026-11-07 launch
  const hub = (
    en: string,
    es: string,
    hero: string,
  ): MetadataRoute.Sitemap[number][] =>
    [en, es].map((path) => ({
      url: `${siteConfig.url}/${path}`,
      lastModified: hubsLastMod,
      changeFrequency: "weekly" as const,
      priority: 0.9,
      // hero first, then the rest of the page's images (Google Images
    // indexes what the sitemap declares, and these pages carry 7-12 each)
    images: safeImages(pageImages[`/${path}`]) ?? [xmlSafe(hero)],
      alternates: {
        languages: {
          en: `${siteConfig.url}/${en}`,
          es: `${siteConfig.url}/${es}`,
          "x-default": `${siteConfig.url}/${en}`,
        },
      },
    }));

  return [
    {
      url: siteConfig.url,
      lastModified: now,
      changeFrequency: "weekly",
      priority: 1,
      alternates: homeAlternates,
    },
    {
      url: `${siteConfig.url}/es`,
      lastModified: now,
      changeFrequency: "weekly",
      priority: 1,
      alternates: homeAlternates,
    },
    // Trust pages (live 2026-11-08): About, Contact, Privacy, each an EN/ES hreflang pair.
    ...([
      ["about", "es/sobre-nosotros"],
      ["contact", "es/contacto"],
      ["privacy", "es/privacidad"],
    ] as const).flatMap(([en, es]) => {
      const alternates = {
        languages: {
          en: `${siteConfig.url}/${en}`,
          es: `${siteConfig.url}/${es}`,
          "x-default": `${siteConfig.url}/${en}`,
        },
      };
      return [en, es].map((path) => ({
        url: `${siteConfig.url}/${path}`,
        lastModified: TRUST_UPDATED,
        changeFrequency: "yearly" as const,
        priority: 0.4,
        alternates,
      }));
    }),
    // Partner funnel (live 2026-12-03): the page for businesses, an EN/ES hreflang pair.
    ...(["partners", "es/partners"] as const).map((path) => ({
      url: `${siteConfig.url}/${path}`,
      lastModified: new Date("2026-12-03"),
      changeFrequency: "monthly" as const,
      priority: 0.5,
      alternates: {
        languages: {
          en: `${siteConfig.url}/partners`,
          es: `${siteConfig.url}/es/partners`,
          "x-default": `${siteConfig.url}/partners`,
        },
      },
    })),
    {
      // Bocas is a destination hub like the other three, but English-only for
      // now (the Spanish cluster is a single article), so it cannot use hub()
      // — that helper emits an EN/ES pair.
      url: `${siteConfig.url}/articles/bocas-del-toro`,
      lastModified: hubsLastMod,
      changeFrequency: "weekly",
      priority: 0.9,
      images: safeImages(pageImages["/articles/bocas-del-toro"]),
    },
    {
      // San Blas hub (2026-11-07): English-only like Bocas, indexes the three San Blas guides.
      url: `${siteConfig.url}/articles/san-blas`,
      lastModified: new Date("2026-11-07"),
      changeFrequency: "weekly",
      priority: 0.9,
      images: safeImages(pageImages["/articles/san-blas"]),
    },
    // ── Destination hubs ────────────────────────────────────────────────────
    ...hub(
      "articles/panama-city",
      "es/articles/panama-city",
      "https://images.pexels.com/photos/17477516/pexels-photo-17477516.jpeg?auto=compress&cs=tinysrgb&w=2400",
    ),
    ...hub(
      "articles/el-valle-de-anton",
      "es/articles/el-valle-de-anton",
      `${siteConfig.url}/images/el-valle/elvalle-crater-hero.webp`,
    ),
    ...hub(
      "articles/boquete",
      "es/articles/boquete",
      `${siteConfig.url}/images/boquete/boquete-hills.webp`,
    ),

    // ── Boquete deep-dive articles (EN ↔ ES pairs) ───────────────────────────
    {
      url: `${siteConfig.url}/articles/hikes-in-boquete`,
      lastModified: new Date("2026-06-01"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/hikes-in-boquete`,
          es: `${siteConfig.url}/es/articles/senderos-en-boquete-guia-completa`,
          "x-default": `${siteConfig.url}/articles/hikes-in-boquete`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/senderos-en-boquete-guia-completa`,
      lastModified: new Date("2026-06-01"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/hikes-in-boquete`,
          es: `${siteConfig.url}/es/articles/senderos-en-boquete-guia-completa`,
          "x-default": `${siteConfig.url}/articles/hikes-in-boquete`,
        },
      },
    },
    {
      url: `${siteConfig.url}/articles/things-to-do-in-boquete-panama`,
      lastModified: new Date("2026-06-01"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/things-to-do-in-boquete-panama`,
          es: `${siteConfig.url}/es/articles/que-hacer-en-boquete-guia-completa`,
          "x-default": `${siteConfig.url}/articles/things-to-do-in-boquete-panama`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/que-hacer-en-boquete-guia-completa`,
      lastModified: new Date("2026-06-01"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/things-to-do-in-boquete-panama`,
          es: `${siteConfig.url}/es/articles/que-hacer-en-boquete-guia-completa`,
          "x-default": `${siteConfig.url}/articles/things-to-do-in-boquete-panama`,
        },
      },
    },
    {
      url: `${siteConfig.url}/articles/tours-in-boquete-panama`,
      lastModified: new Date("2026-06-01"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/tours-in-boquete-panama`,
          es: `${siteConfig.url}/es/articles/tours-en-boquete-panama`,
          "x-default": `${siteConfig.url}/articles/tours-in-boquete-panama`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/tours-en-boquete-panama`,
      lastModified: new Date("2026-06-01"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/tours-in-boquete-panama`,
          es: `${siteConfig.url}/es/articles/tours-en-boquete-panama`,
          "x-default": `${siteConfig.url}/articles/tours-in-boquete-panama`,
        },
      },
    },

    // ── El Valle deep-dive articles (EN ↔ ES pairs) ──────────────────────────
    {
      url: `${siteConfig.url}/articles/hikes-el-valle-de-anton`,
      lastModified: new Date("2026-06-02"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/hikes-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/senderos-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/hikes-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/senderos-el-valle-de-anton`,
      lastModified: new Date("2026-06-02"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/hikes-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/senderos-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/hikes-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/articles/things-to-do-el-valle-de-anton`,
      lastModified: new Date("2026-06-02"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/things-to-do-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/que-hacer-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/things-to-do-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/que-hacer-el-valle-de-anton`,
      lastModified: new Date("2026-06-02"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/things-to-do-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/que-hacer-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/things-to-do-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/articles/tours-en-el-valle-de-anton`,
      lastModified: new Date("2026-06-02"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/tours-en-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/tours-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/tours-en-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/tours-el-valle-de-anton`,
      lastModified: new Date("2026-06-02"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/tours-en-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/tours-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/tours-en-el-valle-de-anton`,
        },
      },
    },

    // ── Caldera Hot Springs (EN ↔ ES pair) ───────────────────────────────────
    {
      url: `${siteConfig.url}/articles/caldera-hot-springs-boquete`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/caldera-hot-springs-boquete`,
          es: `${siteConfig.url}/es/articles/aguas-termales-caldera-boquete`,
          "x-default": `${siteConfig.url}/articles/caldera-hot-springs-boquete`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/aguas-termales-caldera-boquete`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/caldera-hot-springs-boquete`,
          es: `${siteConfig.url}/es/articles/aguas-termales-caldera-boquete`,
          "x-default": `${siteConfig.url}/articles/caldera-hot-springs-boquete`,
        },
      },
    },

    // ── Chorro El Macho Waterfall (EN ↔ ES pair) ─────────────────────────────
    {
      url: `${siteConfig.url}/articles/chorro-el-macho-waterfall-el-valle-de-anton`,
      lastModified: new Date("2026-06-21"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/chorro-el-macho-waterfall-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/cascada-chorro-el-macho-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/chorro-el-macho-waterfall-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/cascada-chorro-el-macho-el-valle-de-anton`,
      lastModified: new Date("2026-06-23"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/chorro-el-macho-waterfall-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/cascada-chorro-el-macho-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/chorro-el-macho-waterfall-el-valle-de-anton`,
        },
      },
    },

    // ── El Valle Day Trip from Panama City (EN ↔ ES pair) ────────────────────
    {
      url: `${siteConfig.url}/articles/el-valle-day-trip-from-panama-city`,
      lastModified: new Date("2026-06-23"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/el-valle-day-trip-from-panama-city`,
          es: `${siteConfig.url}/es/articles/el-valle-de-anton-desde-ciudad-de-panama`,
          "x-default": `${siteConfig.url}/articles/el-valle-day-trip-from-panama-city`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/el-valle-de-anton-desde-ciudad-de-panama`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/el-valle-day-trip-from-panama-city`,
          es: `${siteConfig.url}/es/articles/el-valle-de-anton-desde-ciudad-de-panama`,
          "x-default": `${siteConfig.url}/articles/el-valle-day-trip-from-panama-city`,
        },
      },
    },

    // ── India Dormida Hike (EN ↔ ES pair) ────────────────────────────────────
    {
      url: `${siteConfig.url}/articles/india-dormida-hike-el-valle-de-anton`,
      lastModified: new Date("2026-06-19"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/india-dormida-hike-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/sendero-india-dormida-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/india-dormida-hike-el-valle-de-anton`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/sendero-india-dormida-el-valle-de-anton`,
      lastModified: new Date("2026-06-20"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/india-dormida-hike-el-valle-de-anton`,
          es: `${siteConfig.url}/es/articles/sendero-india-dormida-el-valle-de-anton`,
          "x-default": `${siteConfig.url}/articles/india-dormida-hike-el-valle-de-anton`,
        },
      },
    },

    // ── Single-language guides (no translation pair) ─────────────────────────
    {
      url: `${siteConfig.url}/articles/boquete-coffee-farm-tour`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/boquete-coffee-farm-tour`,
          es: `${siteConfig.url}/es/articles/tour-de-cafe-boquete-fincas-precios-reservar`,
          "x-default": `${siteConfig.url}/articles/boquete-coffee-farm-tour`,
        },
      },
    },
    {
      url: `${siteConfig.url}/articles/lost-waterfalls-boquete-hiking-guide`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/lost-waterfalls-boquete-hiking-guide`,
          es: `${siteConfig.url}/es/articles/cascadas-perdidas-boquete-ruta-precio`,
          "x-default": `${siteConfig.url}/articles/lost-waterfalls-boquete-hiking-guide`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/alquiler-de-bicicletas-boquete`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
      alternates: {
        languages: {
          en: `${siteConfig.url}/articles/boquete-bike-rental`,
          es: `${siteConfig.url}/es/articles/alquiler-de-bicicletas-boquete`,
          "x-default": `${siteConfig.url}/articles/boquete-bike-rental`,
        },
      },
    },
    {
      url: `${siteConfig.url}/es/articles/como-llegar-a-boquete-sin-carro`,
      lastModified: new Date("2026-06-24"),
      changeFrequency: "monthly",
      priority: 0.8,
    },

    // ── Overhauled guide pages (2026-07 image + SEO refresh) ─────────────────
    guide(
      "articles/volcan-baru-hike-sunrise-summit-guide",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/Volcan_Baru_up_close_and_clouded.jpg/1280px-Volcan_Baru_up_close_and_clouded.jpg",
      { en: "articles/volcan-baru-hike-sunrise-summit-guide", es: "es/articles/volcan-baru-como-subir-cima-panama" },
    ),
    guide(
      "es/articles/volcan-baru-como-subir-cima-panama",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/Volcan_Baru_up_close_and_clouded.jpg/1280px-Volcan_Baru_up_close_and_clouded.jpg",
      { en: "articles/volcan-baru-hike-sunrise-summit-guide", es: "es/articles/volcan-baru-como-subir-cima-panama" },
    ),
    guide(
      "articles/boquete-travel-guide",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Aerial_view_of_Boquete%2C_Panama.jpg/1280px-Aerial_view_of_Boquete%2C_Panama.jpg",
      { en: "articles/boquete-travel-guide", es: "es/articles/boquete-panama-guia-completa-itinerario" },
    ),
    guide(
      "es/articles/boquete-panama-guia-completa-itinerario",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Aerial_view_of_Boquete%2C_Panama.jpg/1280px-Aerial_view_of_Boquete%2C_Panama.jpg",
      { en: "articles/boquete-travel-guide", es: "es/articles/boquete-panama-guia-completa-itinerario" },
    ),
    guide(
      "articles/el-valle-de-anton-with-kids",
      "https://images.pexels.com/photos/12861718/pexels-photo-12861718.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/el-valle-de-anton-with-kids", es: "es/articles/el-valle-de-anton-con-ninos-familia" },
    ),
    guide(
      "es/articles/zoologico-el-nispero-el-valle-de-anton",
      "https://images.pexels.com/photos/12861718/pexels-photo-12861718.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "articles/amador-causeway-biomuseo-guide",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/2/20/Causeway_de_Amador_17-12-14.jpg/1280px-Causeway_de_Amador_17-12-14.jpg",
    ),
    guide(
      "articles/bocas-del-toro-island-hopping-guide",
      "https://images.pexels.com/photos/30826590/pexels-photo-30826590.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "articles/casco-viejo-panama-walking-guide",
      "https://images.pexels.com/photos/18049699/pexels-photo-18049699.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "articles/cerro-gaital-cara-iguana-hike-el-valle",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Anton_Valle_foothills_-_Flickr_-_gailhampshire.jpg/1280px-Anton_Valle_foothills_-_Flickr_-_gailhampshire.jpg",
      { en: "articles/cerro-gaital-cara-iguana-hike-el-valle", es: "es/articles/cerro-gaital-cara-iguana-rutas-dificultad" },
    ),
    guide(
      "articles/day-trips-from-panama-city",
      "https://images.pexels.com/photos/17477516/pexels-photo-17477516.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "articles/el-valle-de-anton-waterfalls",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5b/ChorroMachoElValle.jpg/1280px-ChorroMachoElValle.jpg",
      { en: "articles/el-valle-de-anton-waterfalls", es: "es/articles/cascadas-el-valle-de-anton-como-llegar" },
    ),
    guide(
      "articles/finca-lerida-los-quetzales-trail-birdwatching-boquete",
      "https://images.pexels.com/photos/16017280/pexels-photo-16017280.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "articles/panama-canal-tour-miraflores-locks-visitor-guide",
      "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f7/Panama_Canal_Gatun_Locks.jpg/1280px-Panama_Canal_Gatun_Locks.jpg",
    ),
    guide(
      "articles/panama-city-itinerary-3-days",
      "https://images.pexels.com/photos/17477516/pexels-photo-17477516.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "es/articles/aguas-termales-el-valle-de-anton",
      "https://images.pexels.com/photos/920270/pexels-photo-920270.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/el-valle-de-anton-hot-springs-prices-hours-getting-there", es: "es/articles/aguas-termales-el-valle-de-anton" },
    ),
    guide(
      "es/articles/canopy-el-valle-de-anton-cabalgatas-aventura",
      "https://images.pexels.com/photos/28518788/pexels-photo-28518788.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "es/articles/casco-viejo-restaurantes-donde-comer-beber-hospedarse",
      "https://images.pexels.com/photos/18049699/pexels-photo-18049699.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "es/articles/cinta-costera-panama-mercado-mariscos-panama-viejo",
      "https://images.pexels.com/photos/5005136/pexels-photo-5005136.jpeg?auto=compress&cs=tinysrgb&w=1600",
    ),
    guide(
      "es/articles/isla-coiba-buceo-parque-nacional",
      "https://panamaspot.com/images/v2/snowflake-in-panama-2072311431-hero-1920.webp",
      { en: "articles/diving-in-panama", es: "es/articles/isla-coiba-buceo-parque-nacional" },
    ),
    guide(
      "es/articles/que-hacer-en-ciudad-de-panama",
      "https://images.pexels.com/photos/17477516/pexels-photo-17477516.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "es/articles/rafting-boquete-rio-chiriqui",
      "https://images.pexels.com/photos/36791113/pexels-photo-36791113.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    guide(
      "es/articles/san-blas-guna-yala-guia-tours-islas",
      "https://panamaspot.com/images/v2/x-diadup-kuna-yala-panam-c3-a1-hero-1920.webp",
      { en: "articles/san-blas-islands-panama-guna-yala-guide", es: "es/articles/san-blas-guna-yala-guia-tours-islas" },
    ),
    guide(
      "es/articles/como-llegar-a-bocas-del-toro-desde-ciudad-de-panama",
      "https://images.pexels.com/photos/16146741/pexels-photo-16146741.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/how-to-get-to-bocas-del-toro", es: "es/articles/como-llegar-a-bocas-del-toro-desde-ciudad-de-panama" },
    ),

    // ── 2026-09 batch (36 generated guides) ─────────────────────────────────
    sepGuide(
      "articles/best-time-to-visit-boquete",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/best-time-to-visit-panama",
      "https://images.pexels.com/photos/33803480/pexels-photo-33803480.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/boquete-bike-rental",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/boquete-bike-rental", es: "es/articles/alquiler-de-bicicletas-boquete" },
    ),
    sepGuide(
      "articles/boquete-cycling-routes",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/boquete-hot-springs-caldera-vs-los-pozos",
      "https://images.pexels.com/photos/37245214/pexels-photo-37245214.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/cayos-zapatillas-snorkelling-bocas-del-toro",
      "https://images.pexels.com/photos/6149489/pexels-photo-6149489.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/el-valle-de-anton-itinerary-one-day",
      "https://images.pexels.com/photos/30774409/pexels-photo-30774409.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/el-valle-de-anton-itinerary-one-day", es: "es/articles/el-valle-de-anton-en-un-dia-itinerario" },
    ),
    sepGuide(
      "articles/el-valle-de-anton-vs-boquete",
      "https://images.pexels.com/photos/35526169/pexels-photo-35526169.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/how-to-get-to-bocas-del-toro",
      "https://images.pexels.com/photos/16116492/pexels-photo-16116492.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/how-to-get-to-bocas-del-toro", es: "es/articles/como-llegar-a-bocas-del-toro-desde-ciudad-de-panama" },
    ),
    sepGuide(
      "articles/is-panama-safe",
      "https://images.pexels.com/photos/33803476/pexels-photo-33803476.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/panama-city-to-boquete",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/pearl-islands-panama-guide",
      "https://images.pexels.com/photos/36601640/pexels-photo-36601640.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/quetzal-season-boquete-when-where-to-see-resplendent-quetzal",
      "https://images.pexels.com/photos/25489548/pexels-photo-25489548.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/red-frog-beach-bocas-del-toro",
      "https://images.pexels.com/photos/12831912/pexels-photo-12831912.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/renting-a-car-in-panama",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/san-blas-islands-panama-guna-yala-guide",
      "https://images.pexels.com/photos/36601640/pexels-photo-36601640.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/san-blas-islands-panama-guna-yala-guide", es: "es/articles/san-blas-guna-yala-guia-tours-islas" },
    ),
    sepGuide(
      "articles/san-blas-sailing-panama-to-colombia",
      "https://images.pexels.com/photos/36117831/pexels-photo-36117831.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/starfish-beach-bocas-del-toro-playa-estrella-guide",
      "https://images.pexels.com/photos/30032075/pexels-photo-30032075.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "articles/where-to-stay-in-boquete",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/where-to-stay-in-boquete", es: "es/articles/donde-dormir-en-boquete-hoteles-cabanas-hospedaje" },
    ),
    sepGuide(
      "articles/where-to-stay-in-el-valle-de-anton",
      "https://images.pexels.com/photos/13058771/pexels-photo-13058771.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/where-to-stay-in-el-valle-de-anton", es: "es/articles/donde-dormir-el-valle-de-anton" },
    ),
    sepGuide(
      "articles/which-bocas-del-toro-island-to-stay-on",
      "https://images.pexels.com/photos/33990238/pexels-photo-33990238.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/boquete-con-ninos-guia-familiar",
      "https://images.pexels.com/photos/35106208/pexels-photo-35106208.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/boquete-with-kids-family-guide", es: "es/articles/boquete-con-ninos-guia-familiar" },
    ),
    sepGuide(
      "es/articles/bus-albrook-el-valle-de-anton-horarios-precios",
      "https://images.pexels.com/photos/30774387/pexels-photo-30774387.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/chorro-las-mozas-pozas-el-valle-de-anton",
      "https://images.pexels.com/photos/17231782/pexels-photo-17231782.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/chorro-las-mozas-swimming-falls-el-valle", es: "es/articles/chorro-las-mozas-pozas-el-valle-de-anton" },
    ),
    sepGuide(
      "es/articles/cuanto-cuesta-boquete-presupuesto-semana",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/donde-comer-en-el-valle-de-anton",
      "https://images.pexels.com/photos/33703911/pexels-photo-33703911.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/where-to-eat-el-valle-de-anton", es: "es/articles/donde-comer-en-el-valle-de-anton" },
    ),
    sepGuide(
      "es/articles/donde-dormir-el-valle-de-anton",
      "https://images.pexels.com/photos/30774387/pexels-photo-30774387.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/where-to-stay-in-el-valle-de-anton", es: "es/articles/donde-dormir-el-valle-de-anton" },
    ),
    sepGuide(
      "es/articles/el-volcan-baru-esta-activo",
      "https://images.pexels.com/photos/37245225/pexels-photo-37245225.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/volcan-baru-national-park-entry-facts-active", es: "es/articles/el-volcan-baru-esta-activo" },
    ),
    sepGuide(
      "es/articles/feria-de-las-flores-y-del-cafe-boquete",
      "https://images.pexels.com/photos/29207117/pexels-photo-29207117.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/boquete-flower-and-coffee-fair-visitor-guide", es: "es/articles/feria-de-las-flores-y-del-cafe-boquete" },
    ),
    sepGuide(
      "es/articles/mariposario-el-valle-de-anton",
      "https://images.pexels.com/photos/7200711/pexels-photo-7200711.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/mercado-el-valle-de-anton",
      "https://images.pexels.com/photos/15101211/pexels-photo-15101211.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/mi-jardin-es-su-jardin-boquete",
      "https://images.pexels.com/photos/18543358/pexels-photo-18543358.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/piedra-pintada-el-valle-de-anton",
      "https://images.pexels.com/photos/39056910/pexels-photo-39056910.jpeg?auto=compress&cs=tinysrgb&w=1280",
      { en: "articles/piedra-pintada-painted-rock-el-valle-de-anton", es: "es/articles/piedra-pintada-el-valle-de-anton" },
    ),
    sepGuide(
      "es/articles/precios-horarios-el-valle-de-anton",
      "https://images.pexels.com/photos/30774387/pexels-photo-30774387.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    sepGuide(
      "es/articles/tours-en-bicicleta-el-valle-de-anton",
      "https://images.pexels.com/photos/30774401/pexels-photo-30774401.jpeg?auto=compress&cs=tinysrgb&w=1280",
    ),
    // ── PS-V2 guides (managed by ps_launch.py) ──
    {
      ...guide(
        "articles/buying-property-in-panama-as-a-foreigner",
        "https://panamaspot.com/images/social/buying-property-in-panama-as-a-foreigner-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/living-in-panama-as-an-expat",
        "https://panamaspot.com/images/social/living-in-panama-as-an-expat-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/boquete-real-estate",
        "https://panamaspot.com/images/social/boquete-real-estate-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/coronado-panama-real-estate",
        "https://panamaspot.com/images/social/coronado-panama-real-estate-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-residency-visas",
        "https://panamaspot.com/images/social/panama-residency-visas-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/bocas-del-toro-real-estate",
        "https://panamaspot.com/images/social/bocas-del-toro-real-estate-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-condos-for-sale-foreigners",
        "https://panamaspot.com/images/social/panama-condos-for-sale-foreigners-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-land-and-beachfront-property",
        "https://panamaspot.com/images/social/panama-land-and-beachfront-property-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/retiring-in-panama",
        "https://panamaspot.com/images/social/retiring-in-panama-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/pedasi-playa-venao-real-estate",
        "https://panamaspot.com/images/social/pedasi-playa-venao-real-estate-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/stem-cell-therapy-in-panama",
        "https://panamaspot.com/images/social/stem-cell-therapy-in-panama-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/stem-cell-institute-panama-review",
        "https://panamaspot.com/images/social/stem-cell-institute-panama-review-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/healthcare-in-panama-for-foreigners",
        "https://panamaspot.com/images/social/healthcare-in-panama-for-foreigners-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/stem-cell-therapy-cost-panama",
        "https://panamaspot.com/images/social/stem-cell-therapy-cost-panama-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/plastic-surgery-in-panama",
        "https://panamaspot.com/images/social/plastic-surgery-in-panama-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/stem-cell-therapy-autism-ms-panama",
        "https://panamaspot.com/images/social/stem-cell-therapy-autism-ms-panama-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/san-blas-catamaran-charter",
        "https://panamaspot.com/images/social/san-blas-catamaran-charter-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/san-blas-tours-from-panama-city",
        "https://panamaspot.com/images/social/san-blas-tours-from-panama-city-share.jpg",
      { en: "articles/san-blas-tours-from-panama-city", es: "es/articles/tours-a-san-blas-desde-ciudad-de-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-city-to-san-blas",
        "https://panamaspot.com/images/social/panama-city-to-san-blas-share.jpg",
      { en: "articles/panama-city-to-san-blas", es: "es/articles/como-llegar-a-san-blas" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/contadora-ferry-from-panama-city",
        "https://panamaspot.com/images/social/contadora-ferry-from-panama-city-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/tours-a-san-blas-desde-ciudad-de-panama",
        "https://panamaspot.com/images/social/tours-a-san-blas-desde-ciudad-de-panama-share.jpg",
      { en: "articles/san-blas-tours-from-panama-city", es: "es/articles/tours-a-san-blas-desde-ciudad-de-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/hoteles-en-san-blas",
        "https://panamaspot.com/images/social/hoteles-en-san-blas-share.jpg",
      { en: "articles/where-to-stay-in-san-blas", es: "es/articles/hoteles-en-san-blas" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/where-to-stay-in-san-blas",
        "https://panamaspot.com/images/social/where-to-stay-in-san-blas-share.jpg",
      { en: "articles/where-to-stay-in-san-blas", es: "es/articles/hoteles-en-san-blas" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/como-llegar-a-san-blas",
        "https://panamaspot.com/images/social/como-llegar-a-san-blas-share.jpg",
      { en: "articles/panama-city-to-san-blas", es: "es/articles/como-llegar-a-san-blas" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-fishing-lodges",
        "https://panamaspot.com/images/social/panama-fishing-lodges-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-surf-camps",
        "https://panamaspot.com/images/social/panama-surf-camps-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/diving-coiba-national-park",
        "https://panamaspot.com/images/social/diving-coiba-national-park-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/playa-venao-panama",
        "https://panamaspot.com/images/social/playa-venao-panama-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/fishing-in-panama",
        "https://panamaspot.com/images/social/fishing-in-panama-share.jpg",
      { en: "articles/fishing-in-panama", es: "es/articles/pesca-en-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/pesca-en-panama",
        "https://panamaspot.com/images/social/pesca-en-panama-share.jpg",
      { en: "articles/fishing-in-panama", es: "es/articles/pesca-en-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-all-inclusive-resorts",
        "https://panamaspot.com/images/social/panama-all-inclusive-resorts-share.jpg",
      { en: "articles/panama-all-inclusive-resorts", es: "es/articles/hoteles-todo-incluido-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/best-boutique-hotels-casco-viejo",
        "https://panamaspot.com/images/social/best-boutique-hotels-casco-viejo-share.jpg",
      { en: "articles/best-boutique-hotels-casco-viejo", es: "es/articles/hoteles-en-casco-viejo" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/hoteles-todo-incluido-panama",
        "https://panamaspot.com/images/social/hoteles-todo-incluido-panama-share.jpg",
      { en: "articles/panama-all-inclusive-resorts", es: "es/articles/hoteles-todo-incluido-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-eco-jungle-lodges",
        "https://panamaspot.com/images/social/panama-eco-jungle-lodges-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/hoteles-en-bocas-del-toro",
        "https://panamaspot.com/images/social/hoteles-en-bocas-del-toro-share.jpg",
      { en: "articles/which-bocas-del-toro-island-to-stay-on", es: "es/articles/hoteles-en-bocas-del-toro" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/apartment-rentals-panama-city",
        "https://panamaspot.com/images/social/apartment-rentals-panama-city-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/where-to-stay-in-panama-city",
        "https://panamaspot.com/images/social/where-to-stay-in-panama-city-share.jpg",
      { en: "articles/where-to-stay-in-panama-city", es: "es/articles/donde-hospedarse-en-ciudad-de-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/hoteles-en-casco-viejo",
        "https://panamaspot.com/images/social/hoteles-en-casco-viejo-share.jpg",
      { en: "articles/best-boutique-hotels-casco-viejo", es: "es/articles/hoteles-en-casco-viejo" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/todo-incluido-playa-blanca",
        "https://panamaspot.com/images/social/todo-incluido-playa-blanca-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/donde-hospedarse-en-ciudad-de-panama",
        "https://panamaspot.com/images/social/donde-hospedarse-en-ciudad-de-panama-share.jpg",
      { en: "articles/where-to-stay-in-panama-city", es: "es/articles/donde-hospedarse-en-ciudad-de-panama" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/panama-canal-boat-tours",
        "https://panamaspot.com/images/social/panama-canal-boat-tours-share.jpg",
      { en: "articles/panama-canal-boat-tours", es: "es/articles/tour-canal-de-panama-en-barco" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/tour-canal-de-panama-en-barco",
        "https://panamaspot.com/images/social/tour-canal-de-panama-en-barco-share.jpg",
      { en: "articles/panama-canal-boat-tours", es: "es/articles/tour-canal-de-panama-en-barco" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/sendero-los-quetzales-quetzal-boquete",
        "https://panamaspot.com/images/social/sendero-los-quetzales-quetzal-boquete-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/hiking-in-panama-best-trails",
        "https://panamaspot.com/images/social/hiking-in-panama-best-trails-share.jpg",
      { en: "articles/hiking-in-panama-best-trails", es: "es/articles/senderismo-en-panama-mejores-senderos-ciudad" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/sendero-el-pianista-boquete-ruta-dificultad",
        "https://panamaspot.com/images/social/sendero-el-pianista-boquete-ruta-dificultad-share.jpg",
      { en: "articles/el-pianista-trail-boquete", es: "es/articles/sendero-el-pianista-boquete-ruta-dificultad" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/senderismo-en-panama-mejores-senderos-ciudad",
        "https://panamaspot.com/images/social/senderismo-en-panama-mejores-senderos-ciudad-share.jpg",
      { en: "articles/hiking-in-panama-best-trails", es: "es/articles/senderismo-en-panama-mejores-senderos-ciudad" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/el-pianista-trail-boquete",
        "https://panamaspot.com/images/social/el-pianista-trail-boquete-share.jpg",
      { en: "articles/el-pianista-trail-boquete", es: "es/articles/sendero-el-pianista-boquete-ruta-dificultad" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/pipeline-trail-boquete-quetzal-hike",
        "https://panamaspot.com/images/social/pipeline-trail-boquete-quetzal-hike-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/cascadas-perdidas-boquete-ruta-precio",
        "https://panamaspot.com/images/social/cascadas-perdidas-boquete-ruta-precio-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/cerro-la-silla-sendero-amanecer-el-valle",
        "https://panamaspot.com/images/social/cerro-la-silla-sendero-amanecer-el-valle-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/canopy-en-boquete-tree-trek-y-opciones",
        "https://panamaspot.com/images/social/canopy-en-boquete-tree-trek-y-opciones-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/birding-el-valle-de-anton-trails-lodges-season",
        "https://panamaspot.com/images/social/birding-el-valle-de-anton-trails-lodges-season-share.jpg",
      { en: "articles/birding-el-valle-de-anton-trails-lodges-season", es: "es/articles/avistamiento-de-aves-el-valle-de-anton" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/tour-de-cafe-boquete-fincas-precios-reservar",
        "https://panamaspot.com/images/social/tour-de-cafe-boquete-fincas-precios-reservar-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/avistamiento-de-aves-el-valle-de-anton",
        "https://panamaspot.com/images/social/avistamiento-de-aves-el-valle-de-anton-share.jpg",
      { en: "articles/birding-el-valle-de-anton-trails-lodges-season", es: "es/articles/avistamiento-de-aves-el-valle-de-anton" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/geisha-coffee-boquete-where-to-taste",
        "https://panamaspot.com/images/social/geisha-coffee-boquete-where-to-taste-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/boquete-to-bocas-del-toro-shuttle-bus-timing",
        "https://panamaspot.com/images/social/boquete-to-bocas-del-toro-shuttle-bus-timing-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/bajo-mono-boquete-circuito-y-senderos",
        "https://panamaspot.com/images/social/bajo-mono-boquete-circuito-y-senderos-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/fin-de-semana-el-valle-de-anton-2-dias",
        "https://panamaspot.com/images/social/fin-de-semana-el-valle-de-anton-2-dias-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/restaurantes-y-cafeterias-en-boquete",
        "https://panamaspot.com/images/social/restaurantes-y-cafeterias-en-boquete-share.jpg",
      { en: "articles/where-to-eat-in-boquete", es: "es/articles/restaurantes-y-cafeterias-en-boquete" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/where-to-eat-in-boquete",
        "https://panamaspot.com/images/social/where-to-eat-in-boquete-share.jpg",
      { en: "articles/where-to-eat-in-boquete", es: "es/articles/restaurantes-y-cafeterias-en-boquete" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/lugares-turisticos-chiriqui",
        "https://panamaspot.com/images/social/lugares-turisticos-chiriqui-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "articles/best-waterfalls-in-panama-where-to-see-several",
        "https://panamaspot.com/images/social/best-waterfalls-in-panama-where-to-see-several-share.jpg",
      { en: "articles/best-waterfalls-in-panama-where-to-see-several", es: "es/articles/cascadas-en-panama-mejores-como-llegar" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/miradores-de-boquete-vistas-sin-subir-baru",
        "https://panamaspot.com/images/social/miradores-de-boquete-vistas-sin-subir-baru-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/cascadas-en-panama-mejores-como-llegar",
        "https://panamaspot.com/images/social/cascadas-en-panama-mejores-como-llegar-share.jpg",
      { en: "articles/best-waterfalls-in-panama-where-to-see-several", es: "es/articles/cascadas-en-panama-mejores-como-llegar" },
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/lugares-turisticos-de-cocle",
        "https://panamaspot.com/images/social/lugares-turisticos-de-cocle-share.jpg",
      ),
      lastModified: new Date("2026-11-12"),
    },
    {
      ...guide(
        "es/articles/miradores-el-valle-de-anton",
        "https://panamaspot.com/images/social/miradores-el-valle-de-anton-share.jpg",
      ),
      lastModified: new Date("2026-12-28"),
    },
    {
      ...guide(
        "articles/luxury-hotels-panama-city-panama",
        "https://panamaspot.com/images/social/luxury-hotels-panama-city-panama-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "articles/casco-viejo-hotels-by-budget",
        "https://panamaspot.com/images/social/casco-viejo-hotels-by-budget-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "articles/flights-to-san-blas-from-albrook",
        "https://panamaspot.com/images/social/flights-to-san-blas-from-albrook-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "es/articles/vuelo-a-contadora-avioneta-albrook",
        "https://panamaspot.com/images/social/vuelo-a-contadora-avioneta-albrook-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "articles/private-charter-flights-panama",
        "https://panamaspot.com/images/social/private-charter-flights-panama-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "es/articles/alquiler-de-yate-panama",
        "https://panamaspot.com/images/social/alquiler-de-yate-panama-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "articles/yacht-charter-panama-bareboat-vs-crewed",
        "https://panamaspot.com/images/social/yacht-charter-panama-bareboat-vs-crewed-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "articles/pearl-islands-yacht-charter",
        "https://panamaspot.com/images/social/pearl-islands-yacht-charter-share.jpg",
      ),
      lastModified: new Date("2026-12-06"),
    },
    {
      ...guide(
        "es/articles/sendero-la-culebra-boquete-cascadas",
        "https://panamaspot.com/images/social/sendero-la-culebra-boquete-cascadas-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/vintage-cafe-boquete-fincas-de-cafe",
        "https://panamaspot.com/images/social/vintage-cafe-boquete-fincas-de-cafe-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/ecoparque-cerro-la-cruz-boquete-guia",
        "https://panamaspot.com/images/social/ecoparque-cerro-la-cruz-boquete-guia-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/hacienda-mamecillo-jaramillo-boquete-guide",
        "https://panamaspot.com/images/social/hacienda-mamecillo-jaramillo-boquete-guide-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/cascadas-y-senderos-de-horqueta-boquete",
        "https://panamaspot.com/images/social/cascadas-y-senderos-de-horqueta-boquete-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/cascadas-de-bajo-chorro-boquete-los-naranjos",
        "https://panamaspot.com/images/social/cascadas-de-bajo-chorro-boquete-los-naranjos-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/senderos-poco-conocidos-boquete-cascadas",
        "https://panamaspot.com/images/social/senderos-poco-conocidos-boquete-cascadas-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/boquete-long-stay-itineraries-10-30-60-days",
        "https://panamaspot.com/images/social/boquete-long-stay-itineraries-10-30-60-days-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/corregimientos-y-comunidades-de-boquete-guia",
        "https://panamaspot.com/images/social/corregimientos-y-comunidades-de-boquete-guia-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/rios-y-quebradas-de-boquete-guia-geografica",
        "https://panamaspot.com/images/social/rios-y-quebradas-de-boquete-guia-geografica-share.jpg",
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/tour-isla-coiba-desde-santa-catalina",
        "https://panamaspot.com/images/social/tour-isla-coiba-desde-santa-catalina-share.jpg",
      { en: "articles/coiba-island-tours-from-santa-catalina", es: "es/articles/tour-isla-coiba-desde-santa-catalina" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/coiba-island-tours-from-santa-catalina",
        "https://panamaspot.com/images/social/coiba-island-tours-from-santa-catalina-share.jpg",
      { en: "articles/coiba-island-tours-from-santa-catalina", es: "es/articles/tour-isla-coiba-desde-santa-catalina" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/panama-liveaboards-coiba-pacific-dive-cruises",
        "https://panamaspot.com/images/social/panama-liveaboards-coiba-pacific-dive-cruises-share.jpg",
      { en: "articles/panama-liveaboards-coiba-pacific-dive-cruises", es: "es/articles/cruceros-de-buceo-liveaboard-coiba-panama" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/cruceros-de-buceo-liveaboard-coiba-panama",
        "https://panamaspot.com/images/social/cruceros-de-buceo-liveaboard-coiba-panama-share.jpg",
      { en: "articles/panama-liveaboards-coiba-pacific-dive-cruises", es: "es/articles/cruceros-de-buceo-liveaboard-coiba-panama" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/bocas-del-toro-private-boat-catamaran-charters",
        "https://panamaspot.com/images/social/bocas-del-toro-private-boat-catamaran-charters-share.jpg",
      { en: "articles/bocas-del-toro-private-boat-catamaran-charters", es: "es/articles/alquiler-bote-privado-catamaran-bocas-del-toro" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/alquiler-bote-privado-catamaran-bocas-del-toro",
        "https://panamaspot.com/images/social/alquiler-bote-privado-catamaran-bocas-del-toro-share.jpg",
      { en: "articles/bocas-del-toro-private-boat-catamaran-charters", es: "es/articles/alquiler-bote-privado-catamaran-bocas-del-toro" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/peacock-bass-fishing-gatun-lake-panama",
        "https://panamaspot.com/images/social/peacock-bass-fishing-gatun-lake-panama-share.jpg",
      { en: "articles/peacock-bass-fishing-gatun-lake-panama", es: "es/articles/pesca-de-sargento-lago-gatun-panama" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/pesca-de-sargento-lago-gatun-panama",
        "https://panamaspot.com/images/social/pesca-de-sargento-lago-gatun-panama-share.jpg",
      { en: "articles/peacock-bass-fishing-gatun-lake-panama", es: "es/articles/pesca-de-sargento-lago-gatun-panama" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/offshore-fishing-charters-panama-pacific",
        "https://panamaspot.com/images/social/offshore-fishing-charters-panama-pacific-share.jpg",
      { en: "articles/offshore-fishing-charters-panama-pacific", es: "es/articles/pesca-deportiva-altura-pacifico-panama-coiba-hannibal-bank" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/pesca-deportiva-altura-pacifico-panama-coiba-hannibal-bank",
        "https://panamaspot.com/images/social/pesca-deportiva-altura-pacifico-panama-coiba-hannibal-bank-share.jpg",
      { en: "articles/offshore-fishing-charters-panama-pacific", es: "es/articles/pesca-deportiva-altura-pacifico-panama-coiba-hannibal-bank" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/avistamiento-de-ballenas-en-panama",
        "https://panamaspot.com/images/social/avistamiento-de-ballenas-en-panama-share.jpg",
      { en: "articles/whale-watching-in-panama-tours-season-prices", es: "es/articles/avistamiento-de-ballenas-en-panama" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/whale-watching-in-panama-tours-season-prices",
        "https://panamaspot.com/images/social/whale-watching-in-panama-tours-season-prices-share.jpg",
      { en: "articles/whale-watching-in-panama-tours-season-prices", es: "es/articles/avistamiento-de-ballenas-en-panama" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/panama-birding-tours-packages-guides-lodges",
        "https://panamaspot.com/images/social/panama-birding-tours-packages-guides-lodges-share.jpg",
      { en: "articles/panama-birding-tours-packages-guides-lodges", es: "es/articles/tours-de-avistamiento-de-aves-en-panama-paquetes" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/tours-de-avistamiento-de-aves-en-panama-paquetes",
        "https://panamaspot.com/images/social/tours-de-avistamiento-de-aves-en-panama-paquetes-share.jpg",
      { en: "articles/panama-birding-tours-packages-guides-lodges", es: "es/articles/tours-de-avistamiento-de-aves-en-panama-paquetes" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/isla-palenque-gulf-of-chiriqui-boat-trips-lodges",
        "https://panamaspot.com/images/social/isla-palenque-gulf-of-chiriqui-boat-trips-lodges-share.jpg",
      { en: "articles/isla-palenque-gulf-of-chiriqui-boat-trips-lodges", es: "es/articles/isla-palenque-golfo-de-chiriqui-tours-hospedaje" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/isla-palenque-golfo-de-chiriqui-tours-hospedaje",
        "https://panamaspot.com/images/social/isla-palenque-golfo-de-chiriqui-tours-hospedaje-share.jpg",
      { en: "articles/isla-palenque-gulf-of-chiriqui-boat-trips-lodges", es: "es/articles/isla-palenque-golfo-de-chiriqui-tours-hospedaje" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/tour-al-volcan-baru-guias-4x4-precios",
        "https://panamaspot.com/images/social/tour-al-volcan-baru-guias-4x4-precios-share.jpg",
      { en: "articles/volcan-baru-guided-tours-4x4-from-boquete", es: "es/articles/tour-al-volcan-baru-guias-4x4-precios" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/volcan-baru-guided-tours-4x4-from-boquete",
        "https://panamaspot.com/images/social/volcan-baru-guided-tours-4x4-from-boquete-share.jpg",
      { en: "articles/volcan-baru-guided-tours-4x4-from-boquete", es: "es/articles/tour-al-volcan-baru-guias-4x4-precios" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "articles/private-tours-panama-city-canal-guides-drivers",
        "https://panamaspot.com/images/social/private-tours-panama-city-canal-guides-drivers-share.jpg",
      { en: "articles/private-tours-panama-city-canal-guides-drivers", es: "es/articles/tours-privados-ciudad-de-panama-canal-guias" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/tours-privados-ciudad-de-panama-canal-guias",
        "https://panamaspot.com/images/social/tours-privados-ciudad-de-panama-canal-guias-share.jpg",
      { en: "articles/private-tours-panama-city-canal-guides-drivers", es: "es/articles/tours-privados-ciudad-de-panama-canal-guias" },
      ),
      lastModified: new Date("2026-12-29"),
    },
    {
      ...guide(
        "es/articles/excursiones-un-dia-el-valle-de-anton-desde-ciudad-de-panama",
        "https://panamaspot.com/images/social/excursiones-un-dia-el-valle-de-anton-desde-ciudad-de-panama-share.jpg",
      { en: "articles/el-valle-de-anton-day-tour-from-panama-city", es: "es/articles/excursiones-un-dia-el-valle-de-anton-desde-ciudad-de-panama" },
      ),
      lastModified: new Date("2026-12-30"),
    },
    {
      ...guide(
        "articles/el-valle-de-anton-day-tour-from-panama-city",
        "https://panamaspot.com/images/social/el-valle-de-anton-day-tour-from-panama-city-share.jpg",
      { en: "articles/el-valle-de-anton-day-tour-from-panama-city", es: "es/articles/excursiones-un-dia-el-valle-de-anton-desde-ciudad-de-panama" },
      ),
      lastModified: new Date("2026-12-30"),
    },
    {
      ...guide(
        "articles/yacht-rental-san-blas-private-charters",
        "https://panamaspot.com/images/social/yacht-rental-san-blas-private-charters-share.jpg",
      ),
      lastModified: new Date("2026-12-30"),
    },
    {
      ...guide(
        "es/articles/fiestas-en-yate-paseos-atardecer-panama",
        "https://panamaspot.com/images/social/fiestas-en-yate-paseos-atardecer-panama-share.jpg",
      ),
      lastModified: new Date("2026-12-30"),
    },
    {
      ...guide(
        "articles/best-hotels-in-boquete-panama",
        "https://panamaspot.com/images/social/best-hotels-in-boquete-panama-share.jpg",
      { en: "articles/best-hotels-in-boquete-panama", es: "es/articles/hoteles-en-boquete-mejores-hoteles-boutique" },
      ),
      lastModified: new Date("2026-12-31"),
    },
    {
      ...guide(
        "es/articles/hoteles-en-boquete-mejores-hoteles-boutique",
        "https://panamaspot.com/images/social/hoteles-en-boquete-mejores-hoteles-boutique-share.jpg",
      { en: "articles/best-hotels-in-boquete-panama", es: "es/articles/hoteles-en-boquete-mejores-hoteles-boutique" },
      ),
      lastModified: new Date("2026-12-31"),
    },
    {
      ...guide(
        "articles/finca-dos-jefes-coffee-tour-boquete",
        "https://panamaspot.com/images/social/finca-dos-jefes-coffee-tour-boquete-share.jpg",
      ),
      lastModified: new Date("2026-12-31"),
    },
    {
      ...guide(
        "articles/pedasi-homes-for-sale-beachfront-lots",
        "https://panamaspot.com/images/social/pedasi-homes-for-sale-beachfront-lots-share.jpg",
      ),
      lastModified: new Date("2026-12-31"),
    },
    {
      ...guide(
        "articles/panama-bay-fishing-charters-panama-city",
        "https://panamaspot.com/images/social/panama-bay-fishing-charters-panama-city-share.jpg",
      ),
      lastModified: new Date("2026-12-31"),
    },
    {
      ...guide(
        "articles/white-water-rafting-boquete-panama",
        "https://panamaspot.com/images/social/white-water-rafting-boquete-panama-share.jpg",
      ),
      lastModified: new Date("2027-01-01"),
    },
    {
      ...guide(
        "articles/hotels-in-boquete-panama",
        "https://panamaspot.com/images/social/hotels-in-boquete-panama-share.jpg",
      ),
      lastModified: new Date("2027-01-01"),
    },
    {
      ...guide(
        "articles/fishing-in-bocas-del-toro-charters",
        "https://panamaspot.com/images/social/fishing-in-bocas-del-toro-charters-share.jpg",
      ),
      lastModified: new Date("2027-01-01"),
    },
    {
      ...guide(
        "articles/canopy-zipline-el-valle-de-anton",
        "https://panamaspot.com/images/social/canopy-zipline-el-valle-de-anton-share.jpg",
      ),
      lastModified: new Date("2027-01-02"),
    },
    {
      ...guide(
        "articles/panama-boat-charter-private-yachts",
        "https://panamaspot.com/images/social/panama-boat-charter-private-yachts-share.jpg",
      ),
      lastModified: new Date("2027-01-02"),
    },
    {
      ...guide(
        "articles/sailing-in-san-blas-panama",
        "https://panamaspot.com/images/social/sailing-in-san-blas-panama-share.jpg",
      { en: "articles/sailing-in-san-blas-panama", es: "es/articles/catamaran-y-velero-en-san-blas-alquiler-precios" },
      ),
      lastModified: new Date("2027-01-02"),
    },
    {
      ...guide(
        "es/articles/catamaran-y-velero-en-san-blas-alquiler-precios",
        "https://panamaspot.com/images/social/catamaran-y-velero-en-san-blas-alquiler-precios-share.jpg",
      { en: "articles/sailing-in-san-blas-panama", es: "es/articles/catamaran-y-velero-en-san-blas-alquiler-precios" },
      ),
      lastModified: new Date("2027-01-02"),
    },
    // ── /PS-V2 guides ──
  ];
}
