<div align="center">

# cast-index

**Public package index for [Cast](https://github.com/farhaanaliii/cast), the Cargo-inspired C and C++ build tool.**

</div>

Each file in `index/` is one package recipe. A recipe points directly at the upstream git repository, pins an exact tag and revision, and describes how Cast builds it: language, edition, sources, include directories, defines, libraries, platform appends, generated files, and dependencies on other index packages. No build scripts run. No code is stored here, only recipes.

## Using the index

```toml
[registries]
cast = "https://github.com/farhaanaliii/cast-index"

[dependencies.cjson]
version = "1.7.19"
registry = "cast"
```

Then `cast build` fetches, builds, and links it. `cast update` moves to the newest recipe version in the index.

## Packages

44 packages. Run `ls index/` for the full list. Categories covered include JSON, XML, YAML, TOML, logging, testing, benchmarking, HTTP, databases (sqlite3), crypto, compression, regex (pcre2), image (stb), audio, GUI, and CLI parsing.

## Contributing a recipe

1. One file per package: `index/<name>.toml`, lowercase name with hyphens.
2. `git` and `upstream` point at the real upstream repository. No mirrors unless upstream is unreliable or its git tree cannot be built by a recipe, and say why in the pull request. The one current exception is sqlite3: upstream git has no amalgamation and recipes run no build scripts, so the recipe points at a mirror of the unmodified official amalgamation release, with the zip hash recorded in that mirror.
3. Pin exact `tag` and full 40-character `rev`. The rev must be what the tag points to. Exception: upstreams that publish no tags (csv, nanosvg, stb) pin the full `rev` with a date version instead.
4. List exact `sources`. No globs. Generated config headers use the `generate` field, never stored files.
5. Platform differences use `[versions.platforms.windows|linux|macos]` appends. System libraries that ship with the OS go in `libs`. Distro libraries go in `pkg_config` with an install hint.
6. Dependencies on other index packages use `depends`. No build scripts, ever.
7. Prove it: a consumer project depending on the package builds and runs from a fresh `CAST_HOME`. Paste the output in the pull request.
8. Keep the recipe minimal. Only sources needed for the library, no tests, examples, or tools.

## Updating a recipe

`scripts/check-updates.py` compares pinned tags against upstream and proposes bumps. It never merges anything by itself. A version bump is a new `[[versions]]` entry with tag, rev, and any source changes, proven with a fresh consumer build.

## License

Recipe metadata in this repository is MIT licensed. Each package keeps its own upstream license.
