// Runs tests/vectors.json against both generated JavaScript files and compares the
// admin file with Django's own urlify.js (tests/fixtures, Django 5.2) for the base table.
// Usage: node tests/run_vectors.js  (exit code 1 on any mismatch)
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const root = path.resolve(__dirname, '..');
const vectors = JSON.parse(fs.readFileSync(path.join(__dirname, 'vectors.json'), 'utf8'));
let failures = 0;

function fail(message) {
    failures += 1;
    console.log(message);
}

function browserScript(file, patch) {
    const sandbox = {};
    sandbox.window = sandbox;
    sandbox.self = sandbox;
    vm.createContext(sandbox);
    let source = fs.readFileSync(file, 'utf8');
    if (patch) {
        source = patch(source);
    }
    vm.runInContext(source, sandbox);
    return sandbox;
}

// Library build, loaded as CommonJS.
const lib = require(path.join(root, 'src/slugknife/js/slugknife.js'));
for (const v of vectors) {
    const got = lib.slugify(v.input, {language: v.language, maxLength: v.max_length, allowUnicode: v.allow_unicode});
    if (got !== v.expected) {
        fail(`slugknife.js: ${JSON.stringify(v)} -> ${JSON.stringify(got)}`);
    }
}

// Admin build, loaded like a browser script, language passed as Django's page would.
const admin = browserScript(path.join(root, 'src/slugknife/contrib/django/static/admin/js/urlify.js'));
for (const v of vectors) {
    admin.SLUGKNIFE_LANGUAGE = v.language === undefined ? null : v.language;
    const got = admin.URLify(v.input, v.max_length || 0, v.allow_unicode);
    if (got !== v.expected) {
        fail(`admin urlify.js: ${JSON.stringify(v)} -> ${JSON.stringify(got)}`);
    }
}

// Without a language the admin file must give what Django gives, for every character of
// Django's map and for the base-table vectors. Known, intended difference: characters that
// are not in Django's map but decompose to ASCII (NFKD) keep their letter in slugknife.
const django = browserScript(path.join(__dirname, 'fixtures', 'django_urlify_5_2.js'), (source) => source.replace(
    'window.URLify = URLify;', 'window.URLify = URLify; Downcoder.Initialize(); window.DJANGO_MAP = Downcoder.map;'));
const tables = JSON.parse(fs.readFileSync(path.join(root, 'src/slugknife/tables.json'), 'utf8'));
for (const [char, value] of Object.entries(django.DJANGO_MAP)) {
    if (tables.base[char] !== value) {
        fail(`base table differs from Django for ${JSON.stringify(char)}: ${JSON.stringify(tables.base[char])}`);
    }
}
admin.SLUGKNIFE_LANGUAGE = null;
const samples = Object.keys(django.DJANGO_MAP).map((c) => `x${c}y ${c}`)
    .concat(vectors.filter((v) => v.language === undefined && !v.allow_unicode && !v.note).map((v) => v.input));
for (const s of samples) {
    for (const len of [0, 7, 50]) {
        const want = django.URLify(s, len || 200, false);
        const got = admin.URLify(s, len || 200, false);
        if (got !== want) {
            fail(`differs from Django: ${JSON.stringify(s)} len ${len}: django ${JSON.stringify(want)}, slugknife ${JSON.stringify(got)}`);
        }
    }
}

console.log(failures ? `${failures} failure(s)` : `ok, ${vectors.length} vectors, ${samples.length} Django samples`);
process.exit(failures ? 1 : 0);
