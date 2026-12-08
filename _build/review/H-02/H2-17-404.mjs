// POLISH. 404.html has no meta description and no og:image, while every other page in the sitemap has both. A
// shared broken link shows a bare card.
// Exits 1 while either is missing.
import { load, fail, pass } from './harness.mjs';
const h = await load('404.html');
const miss = [];
if (!h.$('meta[name="description"]')) miss.push('meta description');
if (!h.$('meta[property="og:image"]')) miss.push('og:image');
if (miss.length) fail('404.html has no ' + miss.join(' and no '));
pass('404.html has a description and a share picture');
