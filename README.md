# BibLookup

`bib_lookup` looks up a paper by its arXiv id or DOI, and shows the BibTeX entry that each source holds for it: NASA Science Explorer (SciX), doi.org, and arXiv. It also says whether the paper has a known journal version.

---

## Getting set up

1. Clone the repository:

```bash
git clone --single-branch https://github.com/AstroKriel/BibLookup.git
cd BibLookup
```

2. Install dependencies:

```bash
uv sync
```

3. Set the `BIBLOOKUP_ROOT` environment variable to the repo path. Add this to your shell profile (`~/.zshrc`, `~/.bashrc`, etc.):

```bash
export BIBLOOKUP_ROOT=/path/to/BibLookup
```

4. Add your SciX API token, free with a SciX account from `https://scixplorer.org/user/settings/token`. Save the token alone in `configs/scix.secret` at the root of the repo, creating `configs/` if needed, then make the file readable only by you:

```bash
chmod 600 configs/scix.secret
```

Git ignores every file ending in `.secret`, so the token is never committed. The tool never prints the token, and never writes it to its log file, `~/.huginn_logs/bib_lookup.log`. Without a token, SciX is not asked, and doi.org and arXiv still are.

5. Optional: install as a system-wide `uv` tool so `bib_lookup` is available from anywhere:

```bash
uv tool install . --no-cache
```

Run `bib_lookup --help` to see every command. Add `--hide-actions` to leave the individual requests off the terminal; the log file still records them.

---

## Lookup

Give the paper by its arXiv id or its DOI, exactly as it is. Leave it out and the tool asks for it:

```bash
bib_lookup lookup <arxiv-id>
bib_lookup lookup <doi>
bib_lookup lookup
```

| Accepted | e.g. |
|---|---|
| arXiv id | `2006.10256`, `2006.10256v1`, `astro-ph/0601001` |
| DOI | `10.1038/s41586-020-2649-2` |
| arXiv preprint DOI, read as its arXiv id | `10.48550/arXiv.2006.10256` |

Anything else, a URL included, is rejected.

The tool first collects every identifier for the paper, then asks each source in turn, in this order:

1. SciX
2. doi.org
3. arXiv

Every source with an entry shows it as sent, and the first one is marked as the default pick. A source without one says why: not asked, token rejected, not found, no BibTeX served, rate limited, or could not be reached.

For an arXiv id, the tool also says whether the paper has a known journal version, i.e. a DOI from SciX or arXiv that is not the arXiv preprint DOI. "No journal version known" does not mean unpublished: the paper may be published outside SciX, and its authors may never have updated arXiv.

Each source returns one entry per paper, not per version. For an arXiv id with a version, the tool checks that the version exists, and tells you what to write in the entry by hand to cite it.

Requests are paced: arXiv gets at least three seconds between requests.
