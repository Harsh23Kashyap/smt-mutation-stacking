# Third-party notices

## Unslop (design review method)

The site's design review followed the signs list and passes of Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; website/UNSLOP_REVIEW.md records the review.

## Site build tools

The site is built with Vite and TypeScript (both MIT), installed from npm as dev dependencies and not shipped in the built pages.

## Mariposa (method reference)

The mutation methods follow the Mariposa tool by the Secure Foundations Lab (https://github.com/secure-foundations/mariposa, commit 8646e7b, MIT License, Copyright (c) 2023 Secure Foundations Lab). No Mariposa code is copied; src/mutate.py is a fresh Python implementation.

## Solver and Python libraries

Z3 4.12.2 (MIT), numpy 2.2.6 (BSD-3-Clause), scipy 1.15.3 (BSD-3-Clause) and pytest 8.3.5 (MIT) are installed from environment/uv.lock and not redistributed.

## Benchmark queries

The Mariposa benchmark (https://github.com/secure-foundations/mariposa-data, commit 06d0c0a) has no license file, so no query is included in this package.
