// main.ts — entrypoint for news-image-20261206.
//
// Copies the front-page image (entry.png, drawn by render_poster.py and
// shipped in this repository) into $MAKEFUN_OUTPUT_DIR as entry.png, after
// checking that it is a whole, in-limits PNG or JPEG. Node 22, stdlib only,
// no network, deterministic: the same bytes go out on every run.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

// --- tiny CRC-32 (PNG chunk checksums) ------------------------------------
const CRC_TABLE: number[] = (() => {
  const table: number[] = [];
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table.push(c >>> 0);
  }
  return table;
})();

function crc32(buf: Buffer, start: number, end: number): number {
  let c = 0xffffffff;
  for (let i = start; i < end; i += 1) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

// --- format checks ----------------------------------------------------------
function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function checkPng(buf: Buffer): { width: number; height: number } {
  const magic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (!buf.subarray(0, 8).equals(magic)) {
    fail("not a PNG: bad signature");
  }
  let off = 8;
  let width = 0;
  let height = 0;
  let sawIhdr = false;
  let sawIend = false;
  while (off + 8 <= buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString("ascii", off + 4, off + 8);
    const dataStart = off + 8;
    const dataEnd = dataStart + len;
    if (dataEnd + 4 > buf.length) {
      fail(`PNG chunk ${type} runs past the end of the file`);
    }
    const stored = buf.readUInt32BE(dataEnd);
    const actual = crc32(buf, off + 4, dataEnd);
    if (stored !== actual) {
      fail(`PNG chunk ${type} has a bad CRC`);
    }
    if (type === "IHDR") {
      if (len !== 13) fail("PNG IHDR has the wrong length");
      width = buf.readUInt32BE(dataStart);
      height = buf.readUInt32BE(dataStart + 4);
      sawIhdr = true;
    }
    if (type === "IEND") {
      sawIend = true;
      if (dataEnd + 4 !== buf.length) {
        fail("trailing bytes after PNG IEND");
      }
      break;
    }
    off = dataEnd + 4;
  }
  if (!sawIhdr) fail("PNG has no IHDR chunk");
  if (!sawIend) fail("PNG has no IEND chunk");
  return { width, height };
}

function checkJpeg(buf: Buffer): { width: number; height: number } {
  if (buf[0] !== 0xff || buf[1] !== 0xd8) {
    fail("not a JPEG: bad SOI marker");
  }
  let off = 2;
  let width = 0;
  let height = 0;
  let sawSof = false;
  while (off + 4 <= buf.length) {
    if (buf[off] !== 0xff) fail("JPEG segment does not start with 0xFF");
    const marker = buf[off + 1];
    if (marker === 0xd9) {
      if (off + 2 !== buf.length) fail("trailing bytes after JPEG EOI");
      break;
    }
    if (marker === 0xda) {
      // Start of scan: entropy data runs to the EOI marker; find it.
      const eoi = buf.lastIndexOf(Buffer.from([0xff, 0xd9]));
      if (eoi < 0 || eoi + 2 !== buf.length) {
        fail("JPEG scan data has no EOI at the end");
      }
      break;
    }
    const segLen = buf.readUInt16BE(off + 2);
    if (segLen < 2 || off + 2 + segLen > buf.length) {
      fail("JPEG segment runs past the end of the file");
    }
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      height = buf.readUInt16BE(off + 5);
      width = buf.readUInt16BE(off + 7);
      sawSof = true;
    }
    off += 2 + segLen;
  }
  if (!sawSof) fail("JPEG has no SOF segment");
  return { width, height };
}

// --- main -------------------------------------------------------------------
const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "./out";
const target = join(outDir, "entry.png");

let bytes: Buffer;
try {
  bytes = readFileSync(source);
} catch {
  fail(`cannot read ${source}`);
}

if (bytes.length > MAX_BYTES) {
  fail(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}

const isPng = bytes.length >= 8 && bytes[0] === 0x89 && bytes[1] === 0x50;
const isJpeg = bytes.length >= 2 && bytes[0] === 0xff && bytes[1] === 0xd8;
if (!isPng && !isJpeg) {
  fail("entry.png is neither a PNG nor a JPEG (checked the first bytes)");
}

const dims = isPng ? checkPng(bytes) : checkJpeg(bytes);
if (dims.width <= 0 || dims.height <= 0) {
  fail(`image has impossible dimensions ${dims.width}x${dims.height}`);
}
if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
  fail(`image is ${dims.width}x${dims.height}, over the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const written = statSync(target).size;
if (written !== bytes.length) {
  fail(`wrote ${written} bytes but the source is ${bytes.length}`);
}
console.log(
  `wrote ${target} (${dims.width}x${dims.height}, ${written} bytes)`,
);
