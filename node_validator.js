const fs = require("fs");
const net = require("net");

const inputPath = process.argv[2];
const items = JSON.parse(fs.readFileSync(inputPath, "utf8"));
const results = items.map((s) => net.isIPv4(s));
process.stdout.write(JSON.stringify(results));
