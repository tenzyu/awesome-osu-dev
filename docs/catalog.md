# Discovery catalog

Generated from the canonical `registry/`. Unlike the README, this includes unverified leads, historical references, and resources with unresolved terms. Each record links its primary evidence, limitations, tags and relationships.

Do not interpret a lead as an endorsement, or a missing entry as proof that no implementation exists.

## Official Projects

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [osu! API v1](https://github.com/ppy/osu-api) ([record](../registry/resources/lead-ppy-osu-api.json)) | documented | historical | all / agnostic | unknown | Catalog only: Legacy osu! public API repository and wiki. |
| [osu! API v2](https://osu.ppy.sh/docs/) ([record](../registry/resources/api-v2.json)) | documented | unknown | all / agnostic | unknown | Selected: Official OAuth and API endpoint documentation for permitted metadata integrations. |
| [osu! file formats](https://osu.ppy.sh/wiki/en/Client/File_formats) ([record](../registry/resources/file-formats.json)) | documented | unknown | all / stable, lazer | unknown | Selected: Official entry point for beatmap, storyboard, replay and archive format specifications. |
| [osu!lazer](https://github.com/ppy/osu) ([record](../registry/resources/osu.json)) | documented | not-archived | all / lazer | MIT | Selected: Reference game implementation for gameplay, difficulty, beatmap processing and custom rulesets. |
| [osu!wiki](https://github.com/ppy/osu-wiki) ([record](../registry/resources/osu-wiki.json)) | documented | not-archived | all / stable, lazer | unknown | Selected: Community-maintained game documentation, terminology and format specifications. |
| [osu-resources](https://github.com/ppy/osu-resources) ([record](../registry/resources/osu-resources.json)) | documented | unknown | all / lazer | unknown | Selected: Official game asset package used by lazer, useful for reference rendering and audio experiments. |
| [osu-web](https://github.com/ppy/osu-web) ([record](../registry/resources/osu-web.json)) | documented | not-archived | all / unknown | AGPL-3.0 | Selected: Website implementation for studying beatmap metadata, score APIs and community workflows. |
| [osu.Framework](https://github.com/ppy/osu-framework) ([record](../registry/resources/framework.json)) | documented | not-archived | agnostic / lazer | MIT | Selected: Reusable C# game framework and upstream reference for input, graphics, audio and visual testing. |

## Game Engines and Alternative Clients

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [McOsu](https://store.steampowered.com/app/607260/McOsu/) ([record](../registry/resources/mcosu.json)) | documented | unknown | std / alternative | unknown | Selected: Offline standard practice client with difficulty overrides, section seeking and first-person or VR modes. |
| [osu! Practice Fork](https://github.com/Tiki2TGT/osu-practice-vibecode) ([record](../registry/resources/practice-fork.json)) | documented | experimental | std / alternative, lazer | unknown | Selected: Experimental lazer fork adding persistent checkpoints, preroll, seeking and rapid retries. |
| [osu-rs](https://github.com/nevihub/osu-rs) ([record](../registry/resources/osu-rs.json)) | documented | experimental | std / alternative | MIT | Selected: Rust standard practice client with upstream-oriented semantics and an accompanying compatibility oracle. |
| [Ritsu](https://github.com/Azuuryy/ritsu) ([record](../registry/resources/ritsu.json)) | documented | experimental | std / alternative | MIT | Catalog only: Standalone local lazer-derived training client with local profiles and progress. |
| [Tapweave](https://github.com/Martin-Karsten/tapweave) ([record](../registry/resources/tapweave.json)) | documented | experimental | std / alternative | MIT | Selected: Odin and WebAssembly standard-compatible browser engine with pinned upstream validation. |

## Custom Rulesets

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [BmsRuleset](https://github.com/QingQiz/BmsRuleset) ([record](../registry/resources/lead-qingqiz-bmsruleset.json)) | documented | experimental | custom / lazer | AGPL-3.0 | Selected: Ruleset for BMS-family chart formats with single-play and double-play layouts. |
| [Cytosu](https://github.com/GSculerlor/Cytosu) ([record](../registry/resources/lead-gsculerlor-cytosu.json)) | documented | experimental | custom / lazer | unknown | Catalog only: Experimental custom gameplay ruleset with proof-of-concept prereleases. |
| [FPSosu](https://github.com/theokrueger/FPSosu) ([record](../registry/resources/fpsosu.json)) | documented | unknown | std, custom / lazer | unknown | Selected: Custom ruleset projecting standard beatmaps into a first-person aiming task. |
| [gamebosu](https://github.com/Game4all/gamebosu) ([record](../registry/resources/lead-game4all-gamebosu.json)) | documented | experimental | custom / lazer | unknown | Selected: Proof of concept embedding a playable Game Boy within lazer to demonstrate framework capabilities. |
| [hishigata](https://github.com/LumpBloom7/hishigata) ([record](../registry/resources/lead-lumpbloom7-hishigata.json)) | documented | experimental | custom / lazer | MIT | Selected: Custom ruleset based on Project Rhombus. |
| [mosu](https://github.com/p-720/mosu) ([record](../registry/resources/lead-p-720-mosu.json)) | documented | discontinued | unknown / lazer | unknown | Catalog only: Discontinued ruleset whose author reports it is blocked by newer official clients. |
| [O2Lazer](https://github.com/sumiyuki727/O2Lazer) ([record](../registry/resources/o2lazer.json)) | documented | historical | custom / lazer | unknown | Catalog only: Historical O2Jam custom ruleset reading native OJN and OJM libraries. |
| [osu.Game.Rulesets.HoLLy](https://github.com/holly-hacker/osu.Game.Rulesets.HoLLy) ([record](../registry/resources/lead-holly-hacker-osu-game-rulesets-holly.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [pippidon](https://github.com/jorolf/pippidon) ([record](../registry/resources/lead-jorolf-pippidon.json)) | documented | historical | custom / lazer | unknown | Selected: Example custom ruleset project for studying lazer extension architecture. |
| [rurusetto-addon](https://github.com/Flutterish/rurusetto-addon) ([record](../registry/resources/lead-flutterish-rurusetto-addon.json)) | documented | unknown | custom / lazer | unknown | Catalog only: Historical in-client interface to browse the rulesets.info wiki and manage rulesets. |
| [rush](https://github.com/Beamographic/rush) ([record](../registry/resources/lead-beamographic-rush.json)) | documented | experimental | custom / lazer | MIT | Selected: Muse Dash-inspired custom ruleset prototype for lazer. |
| [sentakki](https://github.com/LumpBloom7/sentakki) ([record](../registry/resources/sentakki.json)) | documented | unknown | custom / lazer | unknown | Selected: Maimai-inspired custom ruleset with dedicated gameplay and editing examples. |
| [Sticks](https://github.com/zanthous/Sticks) ([record](../registry/resources/lead-zanthous-sticks.json)) | documented | experimental | custom / lazer | source-available (noncommercial; see LICENSE.md) | Catalog only: External dual-analogue-controller ruleset prototype. |

## Parsers and Serialization

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [corsace-parser](https://github.com/Corsace/corsace-parser) ([record](../registry/resources/lead-corsace-corsace-parser.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [LAsOsuBeatmapParser](https://github.com/SK-la/LAsOsuBeatmapParser) ([record](../registry/resources/lead-sk-la-lasosubeatmapparser.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [LegacyScoreDecoder](https://github.com/ppy/osu/blob/master/osu.Game/Scoring/Legacy/LegacyScoreDecoder.cs) ([record](../registry/resources/legacy-score-decoder.json)) | source-verified | not-archived | all / stable, lazer | MIT | Selected: Official version-aware replay decoder with beatmap hash resolution and legacy score semantics. |
| [osr-parser](https://github.com/SailorSnoW/osr-parser) ([record](../registry/resources/sailor-osr-parser.json)) | documented | not-archived | unknown / agnostic | unknown | Selected: Rust library for reading and writing osu! score replay files following the documented OSR format. |
| [osr-parser (486c fork)](https://github.com/486c/osr-parser) ([record](../registry/resources/lead-486c-osr-parser.json)) | documented | not-archived | unknown / agnostic | unknown | Catalog only: Fork of SailorSnoW/osr-parser with identical retrieved README blob. |
| [osr-rs](https://github.com/remeliah/osr-rs) ([record](../registry/resources/osr-rs.json)) | source-verified | not-archived | unknown / stable, lazer | MIT | Selected: Rust reader and writer for stable and lazer replay files including compressed input, score and lifebar data. |
| [osrparse](https://github.com/kszlim/osu-replay-parser) ([record](../registry/resources/osrparse.json)) | documented | unknown | unknown / unknown | unknown | Selected: Python reader and writer for OSR replay data and compressed input streams. |
| [osu-beatmap-parser](https://github.com/112batuhan/osu-beatmap-parser) ([record](../registry/resources/lead-112batuhan-osu-beatmap-parser.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osu-beatmap-parser](https://github.com/Paladynee/osu-beatmap-parser) ([record](../registry/resources/lead-paladynee-osu-beatmap-parser.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osu-beatmap-parser](https://docs.rs/crate/osu-beatmap-parser/latest/builds) ([record](../registry/resources/osu-beatmap-parser.json)) | documented | unknown | unknown / unknown | unknown | Catalog only: Rust beatmap parser package documented by its published crate builds. |
| [osu-beatmap-parser (SailorSnoW)](https://github.com/SailorSnoW/osu-beatmap-parser) ([record](../registry/resources/lead-sailorsnow-osu-beatmap-parser.json)) | documented | not-archived | unknown / agnostic | unknown | Selected: Rust beatmap reader and writer with documented BeatmapLevel manipulation API. |
| [osu-parser](https://github.com/NerdFleury/osu-parser) ([record](../registry/resources/nerdfleury-osu-parser.json)) | documented | unknown | std / agnostic | unknown | Catalog only: Rust replay parser limited to osu!standard according to its README. |
| [osu-parsers](https://github.com/kionell/osu-parsers) ([record](../registry/resources/osu-parsers-ts.json)) | documented | unknown | all / unknown | unknown | Selected: Browser-compatible TypeScript encoders and decoders derived from lazer, including replay LZMA handling. |
| [osu-replay-parser (cmyui)](https://github.com/cmyui/osu-replay-parser) ([record](../registry/resources/gh-resource-f6769b3831f99590.json)) | documented | historical | unknown / unknown | unknown | Catalog only: Historical replay parser whose README directs users to cmyui_pkg replay module. |
| [osu_replay_parser](https://github.com/LarsBollmann/osu_replay_parser) ([record](../registry/resources/lars-osu-replay-parser.json)) | source-verified | not-archived | unknown / agnostic | unknown | Selected: Pure Rust replay parser with a byte-buffer API and no declared system dependencies. |
| [osuparse](https://github.com/ArniDagur/osuparse) ([record](../registry/resources/lead-arnidagur-osuparse.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osuparse](https://github.com/eltrufas/osuparse) ([record](../registry/resources/osuparse.json)) | documented | historical | unknown / unknown | GPL-3.0 | Selected: Rust crate for parsing osu! beatmap files with a parse_beatmap string API. |
| [OsuParsers](https://github.com/mrflashstudio/OsuParsers) ([record](../registry/resources/osuparsers-cs.json)) | documented | unknown | unknown / unknown | unknown | Selected: C# readers for beatmaps, storyboards, replays and database formats. |
| [parsecore](https://github.com/Apart-Studio/parsecore) ([record](../registry/resources/parsecore.json)) | documented | archived | all / lazer | MIT | Catalog only: Python beatmap parser and all-mode mod, star-rating and PP implementation used in BoBERT pretraining. |
| [rosu-map](https://github.com/MaxOhn/rosu-map) ([record](../registry/resources/rosu-map.json)) | documented | not-archived | unknown / unknown | MIT | Selected: Rust beatmap encoder and decoder with a DecodeBeatmap trait for selective section parsing. |
| [rplpa](https://github.com/Wieku/rplpa) ([record](../registry/resources/gh-resource-a7c232401a39c26f.json)) | documented | unknown | unknown / unknown | unknown | Catalog only: Go library for parsing and writing osu! replay files. |
| [slider](https://pypi.org/project/slider/) ([record](../registry/resources/slider-py.json)) | documented | unknown | unknown / unknown | LGPL-3.0-or-later | Selected: Python utilities for manipulating osu! files and data. |

## Difficulty and Performance

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [akatsuki-pp-go](https://github.com/osuakatsuki/akatsuki-pp-go) ([record](../registry/resources/lead-osuakatsuki-akatsuki-pp-go.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Go bindings for difficulty/PP. |
| [akatsuki-pp-js](https://github.com/shockpast/akatsuki-pp-js) ([record](../registry/resources/lead-shockpast-akatsuki-pp-js.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: JavaScript PP bindings. |
| [Akatsuki.PP](https://github.com/osuakatsuki/akatsuki.pp) ([record](../registry/resources/lead-osuakatsuki-akatsuki-pp.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: C# bindings for difficulty/PP. |
| [ezpp!](https://github.com/oamaok/ezpp) ([record](../registry/resources/lead-oamaok-ezpp.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Browser PP calculator. |
| [gosu-pp](https://github.com/Wieku/gosu-pp) ([record](../registry/resources/gosu-pp.json)) | documented | experimental | std / unknown | unknown | Catalog only: Go performance calculator originating from danser-go code. |
| [oppai-ng](https://github.com/francesco149/oppai-ng) ([record](../registry/resources/lead-francesco149-oppai-ng.json)) | documented | historical | std, taiko / stable | Unlicense | Selected: C89 difficulty and performance calculator, including experimental taiko support. |
| [osu-catch-stable](https://github.com/kionell/osu-catch-stable) ([record](../registry/resources/ts-catch-stable.json)) | documented | not-archived | catch / stable | MIT | Selected: TypeScript port of catch conversion, mod application and difficulty/performance calculations based on lazer source. |
| [osu-mania-stable](https://github.com/kionell/osu-mania-stable) ([record](../registry/resources/ts-mania-stable.json)) | documented | not-archived | mania / stable | MIT | Selected: TypeScript port of mania conversion, mod application and difficulty/performance calculations based on lazer source. |
| [osu-pp-calculator](https://github.com/kionell/osu-pp-calculator) ([record](../registry/resources/osu-pp-calculator-ts.json)) | documented | unknown | unknown / lazer | unknown | Selected: TypeScript calculation library with custom clock rate, beatmap strain and replay simulation outputs. |
| [osu-standard-stable](https://github.com/kionell/osu-standard-stable) ([record](../registry/resources/ts-standard-stable.json)) | documented | not-archived | std / stable | MIT | Selected: TypeScript port of standard conversion, mod application and difficulty/performance calculations based on lazer source. |
| [osu-strain](https://github.com/jamuwu/osu-strain) ([record](../registry/resources/lead-jamuwu-osu-strain.json)) | documented | historical | std / stable | unknown | Selected: Chunked aim and speed strain extraction using pyttanko. |
| [osu-taiko-stable](https://github.com/kionell/osu-taiko-stable) ([record](../registry/resources/ts-taiko-stable.json)) | documented | not-archived | taiko / stable | MIT | Selected: TypeScript port of taiko conversion, mod application and difficulty/performance calculations based on lazer source. |
| [osu-tools](https://github.com/ppy/osu-tools) ([record](../registry/resources/osu-tools.json)) | documented | not-archived | all / lazer | MIT | Selected: Official command-line difficulty and performance tooling for reference calculations. |
| [osu_skills_rs](https://github.com/Kuuuube/osu_skills_rs) ([record](../registry/resources/osu-skills-rs.json)) | discovered | unknown | unknown / agnostic | unknown | Catalog only: Discovery lead: Rust implementation of osu!Skills referenced by osu!Pulse. |
| [rosu-pp](https://github.com/MaxOhn/rosu-pp) ([record](../registry/resources/rosu-pp.json)) | documented | not-archived | all / lazer | MIT | Selected: Rust port of upstream difficulty and performance calculations for all four game modes. |
| [rosu-pp-js](https://github.com/MaxOhn/rosu-pp-js) ([record](../registry/resources/rosu-pp-js.json)) | documented | unknown | all / lazer | unknown | Selected: WebAssembly bindings to rosu-pp for JavaScript and browser-side difficulty calculations. |
| [rosu-pp-py](https://github.com/MaxOhn/rosu-pp-py) ([record](../registry/resources/rosu-pp-py.json)) | documented | unknown | all / lazer | unknown | Selected: PyO3 bindings exposing rosu-pp calculators to Python data-analysis workflows. |

## Replay Analysis and Simulation

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [Circleguard](https://github.com/circleguard/circleguard) ([record](../registry/resources/circleguard.json)) | documented | unknown | std / unknown | unknown | Selected: Offline replay viewer and integrity-analysis toolkit for inspecting recorded play. |
| [mania-replay-renderer (Speechless)](https://github.com/Speechless-10308/mania-replay-renderer) ([record](../registry/resources/lead-speechless-10308-mania-replay-renderer.json)) | documented | not-archived | mania / stable, lazer | unknown | Selected: Browser-side native mania replay decoding, rejudgement and rendering for stable and lazer. |
| [OSRA](https://github.com/NeekoVN/osra) ([record](../registry/resources/osra.json)) | documented | unknown | std / unknown | unknown | Selected: Browser-side replay telemetry including aim/tap desynchronization, cursor kinematics and timing distributions. |
| [osu! Miss Analyzer](https://github.com/theregoesmysanity/osumissanalyzer) ([record](../registry/resources/lead-theregoesmysanity-osumissanalyzer.json)) | documented | historical | std / stable | unknown | Selected: Interactive visualization of misses from replay and matching beatmap files. |
| [osu-aim-analyzer](https://github.com/rgbeing/osu-aim-analyzer) ([record](../registry/resources/aim-analyzer.json)) | documented | unknown | std / unknown | unknown | Selected: Replay analysis using linear regression to investigate spatial aim error and tablet-range rotation. |
| [osu-critique](https://github.com/ranelb/osu-critique) ([record](../registry/resources/critique.json)) | documented | not-archived | std / unknown | MIT | Selected: Local per-object replay metrics with spatial and temporal error, pattern classification and validation gates. |
| [osu_analysis](https://github.com/abraker-osu/osu_analysis) ([record](../registry/resources/osu-analysis.json)) | documented | not-archived | std, mania / unknown | MIT | Selected: Pandas-oriented Python library for beatmap, replay and score analysis in standard and mania. |
| [osuReplayAnalyzer (firedigger)](https://github.com/firedigger/osureplayanalyzer) ([record](../registry/resources/lead-firedigger-osureplayanalyzer.json)) | documented | historical | std / stable | unknown | Catalog only: Offline replay analysis for identifying suspicious statistical patterns. |
| [Replay analyzer (osu.report)](https://analyzer.osu.report/) ([record](../registry/resources/replay-report-analyzer.json)) | discovered | unknown | unknown / agnostic | unknown | Catalog only: Discovery lead: replay timing and input-distribution analysis. |
| [ReplayAnalyzer](https://github.com/cmyui/ReplayAnalyzer) ([record](../registry/resources/replayanalyzer-cmyui.json)) | documented | not-archived | std / unknown | unknown | Selected: C# replay simulation with hit-result counts and slider tick/end statistics. |
| [replayviewer-js](https://github.com/daladal/replayviewer-js) ([record](../registry/resources/replayviewer-js.json)) | documented | not-archived | all / stable, lazer | MIT | Selected: TypeScript replay parser, re-judging engine and synchronized canvas renderer for all four rulesets. |
| [Rewind](https://github.com/abstrakt8/rewind) ([record](../registry/resources/rewind.json)) | documented | unknown | std / unknown | unknown | Selected: Interactive replay inspection with scrubbing, variable speed and hit-error visualization. |
| [ScoreProcessor](https://github.com/ppy/osu/blob/master/osu.Game/Rulesets/Scoring/ScoreProcessor.cs) ([record](../registry/resources/score-processor.json)) | source-verified | not-archived | all / lazer | MIT | Selected: Official score-state processor exposing judgement-driven score, accuracy and replay-reset state. |
| [Ultimate osu! Analyzer](https://github.com/abraker95/ultimate_osu_analyzer) ([record](../registry/resources/ultimate-analyzer.json)) | documented | historical | std, mania / unknown | unknown | Selected: Historical GUI and embedded analysis console for studying patterns, player performance and PP development. |

## Pattern Recognition and Retrieval

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [BeatInsight](https://github.com/HaikonCF/BeatInsight) ([record](../registry/resources/beatinsight.json)) | documented | experimental | unknown / stable, lazer | unknown | Selected: Local beatmap analysis with pattern, section and skill-pressure classification. |
| [Mapperator](https://github.com/mappingtools/Mapperator) ([record](../registry/resources/mapperator.json)) | documented | not-archived | unknown / agnostic | unknown | Selected: Library for rhythm and spacing pattern retrieval and geometric reconstruction of playable beatmaps. |
| [OSU STREAM DETECTOR](https://github.com/osufiles/OSU-STREAM-DETECTOR) ([record](../registry/resources/stream-detector.json)) | documented | unknown | std / unknown | unknown | Selected: Local library search for stream maps using BPM constraints, also distributed as osustreams. |
| [osu! Beatmap Atlas](https://osu-atlas.ameo.dev/) ([record](../registry/resources/beatmap-atlas.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Interactive visualization of map embeddings derived from player top-play co-occurrence. |
| [osu!Pulse](https://pulse.layendan.dev/) ([record](../registry/resources/osu-pulse.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Map similarity and play-history recommendations using skill and difficulty features. |
| [osu!re:search](https://search.huismetbenen.nl/) ([record](../registry/resources/osu-research-search.json)) | discovered | unknown | unknown / agnostic | unknown | Catalog only: Discovery lead: beatmap search with advanced filters. |
| [osu-beatmap-unpredictability](https://github.com/Setsukou727/osu-beatmap-unpredictability) ([record](../registry/resources/unpredictability.json)) | documented | experimental | std / agnostic | unknown | Selected: Experimental metric for beatmap pattern diversity and unpredictability. |
| [osu-map-analyzer (Rust)](https://hanami.yorunoken.com/map-analyzer) ([record](../registry/resources/map-analyzer-rust.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Rust stream and jump analyzer library 0.2.9. |
| [OsuMapMatcher](https://github.com/Ayreth/OsuMapMatcher) ([record](../registry/resources/mapmatcher.json)) | documented | not-archived | std / stable, lazer | MIT | Selected: Structural whole-map retrieval with weighted similarity, negative examples, divergence and constrained steering. |
| [Rekosu](https://osu.rekosu.sh/) ([record](../registry/resources/rekosu.json)) | discovered | unknown | unknown / agnostic | unknown | Catalog only: Discovery lead: learned beatmap similarity search. |
| [Tillerino](https://github.com/tillerino/tillerinobot) ([record](../registry/resources/lead-tillerino-tillerinobot.json)) | documented | unknown | std / agnostic | unknown | Selected: IRC frontend and backend components for ppaddict recommendation services. |

## Machine Learning and Foundation Models

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [BoBERT](https://github.com/token03/bobert) ([record](../registry/resources/bobert.json)) | documented | not-archived | all / agnostic | MIT | Selected: Bidirectional beatmap representation model with local and global attention, crop contrast and a CPU-oriented distilled encoder. |
| [BoBERT model weights](https://huggingface.co/token03/bobert) ([record](../registry/resources/bobert-weights.json)) | discovered | unknown | all / agnostic | unknown | Catalog only: Discovery lead: pretrained checkpoint linked by the project README. |
| [BoBERT token encoder](https://github.com/token03/bobert/blob/master/core/model.py) ([record](../registry/resources/bobert-tokens.json)) | source-verified | not-archived | all / agnostic | MIT | Selected: BobertEncoder.encode exposes packed contextual tokens and optional global-layer token outputs for downstream segment experiments. |
| [CM3P](https://github.com/OliBomby/CM3P) ([record](../registry/resources/cm3p.json)) | documented | not-archived | unknown / agnostic | MIT | Selected: Contrastive beatmap and metadata encoders with optional audio conditioning for retrieval and downstream learning. |
| [CM3P local embeddings](https://github.com/OliBomby/CM3P/blob/master/README.md) ([record](../registry/resources/cm3p-local.json)) | documented | not-archived | unknown / agnostic | MIT | Selected: Inference example exposes beatmap_embeds at approximately 16-second intervals for time-localized representation experiments. |
| [CM3P model weights](https://huggingface.co/OliBomby/CM3P) ([record](../registry/resources/cm3p-weights.json)) | discovered | unknown | unknown / agnostic | unknown | Catalog only: Discovery lead: pretrained checkpoint linked by the project README. |
| [osuBERT](https://github.com/khang06/osuBERT) ([record](../registry/resources/osubert.json)) | documented | not-archived | std / agnostic | unknown | Selected: Pretrained masked beatmap encoder with a standard-map checkpoint described by its author. |
| [osuBERT-v7-mask weights](https://huggingface.co/khangaroo/osuBERT-v7-mask) ([record](../registry/resources/osubert-weights.json)) | discovered | unknown | std / agnostic | unknown | Catalog only: Discovery lead: pretrained checkpoint linked by the project README. |

## Generative Modeling

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [Beat Learning](https://github.com/sedthh/BeatLearning) ([record](../registry/resources/beat-learning.json)) | documented | historical | std / agnostic | unknown | Selected: Research code and models for rhythm chart generation, including beatmap tokenization. |
| [Beatmap-Patternizer](https://github.com/coremaze/Beatmap-Patternizer) ([record](../registry/resources/patternizer.json)) | documented | unknown | std / agnostic | unknown | Selected: Reconstructs a beatmap using supplied local singletap/aim pattern files. |
| [Mapperatorinator](https://github.com/OliBomby/Mapperatorinator) ([record](../registry/resources/mapperatorinator.json)) | documented | not-archived | all / agnostic | MIT | Selected: Spectrogram-conditioned beatmap generation and automated modding framework supporting all modes. |
| [osu!dreamer](https://github.com/jaswon/osu-dreamer) ([record](../registry/resources/osu-dreamer.json)) | documented | unknown | std / agnostic | unknown | Selected: Diffusion-based beatmap generation research implementation. |
| [osu-diffusion](https://github.com/OliBomby/osu-diffusion) ([record](../registry/resources/osu-diffusion.json)) | documented | historical | std / agnostic | unknown | Selected: Transformer-backed diffusion for generating standard hit-object coordinates from rhythm and spacing. |
| [osumapper](https://github.com/kotritrona/osumapper) ([record](../registry/resources/osumapper.json)) | documented | historical | std, mania / agnostic | unknown | Selected: TensorFlow-based automatic mapping with standard and mania examples. |
| [osuT5](https://github.com/gyataro/osuT5) ([record](../registry/resources/osut5.json)) | documented | historical | unknown / agnostic | unknown | Catalog only: Transformer encoder-decoder mapping spectrograms to hit-object events. |

## Player Modeling and Coaching

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [AimMod](https://github.com/veryCrunchy/aimmod) ([record](../registry/resources/aimmod.json)) | documented | not-archived | std / stable, lazer | unknown | Selected: Desktop coaching suite for replay analysis, practice task selection and retesting. |
| [CirclePulse](https://osu.ppy.sh/community/forums/topics/2207045) ([record](../registry/resources/circlepulse.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Forum discovery lead; author thread not retrieved. |
| [DeMotione osu! coach](https://github.com/DeMotione/osu-coach) ([record](../registry/resources/coach-demotione.json)) | documented | not-archived | std / unknown | MIT | Selected: Replay-based skill measurement, goal-specific practice search and training plans. |
| [osu! Stamina Trainer](https://github.com/ojcastaneda/osu-stamina-trainer) ([record](../registry/resources/stamina-trainer.json)) | documented | unknown | std / unknown | unknown | Selected: Standard stamina-oriented map recommendation system with separate bot and server components. |
| [osu!helper (2026)](https://github.com/vysedevs/osuhelper) ([record](../registry/resources/osu-helper-2026.json)) | documented | not-archived | unknown / stable | unknown | Catalog only: Windows skill assessment, map recommendation and local replay inspection companion. |
| [osu!mania Skill Analyzer](https://github.com/Ruikosan/osu-mania-skill-analyzer) ([record](../registry/resources/mania-skill-analyzer.json)) | documented | unknown | mania / unknown | MIT | Selected: Japanese and English replay analysis for per-finger errors, LN, jack and density skill profiles. |
| [osu-improvement-companion](https://github.com/monogutsy/osu-improvement-companion) ([record](../registry/resources/improvement-companion.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: OAuth-integrated osu!Hub practice planner and replay analysis web application. |
| [osu-local-profiles](https://github.com/jonathant09/osu-local-profiles) ([record](../registry/resources/local-profiles.json)) | documented | not-archived | all / stable, lazer | AGPL-3.0 | Selected: Offline score history with filtering and PP recalculation for local gameplay analysis. |
| [osu-replay-analysis](https://github.com/toroktomi/osu-replay-analysis) ([record](../registry/resources/replay-predictor.json)) | documented | experimental | std / unknown | unknown | Selected: Note-level replay simulation for player weakness estimation and unplayed-map accuracy prediction. |
| [osu-skillpicker](https://github.com/dxqshka/osu-skillpicker) ([record](../registry/resources/skillpicker.json)) | documented | experimental | std / agnostic | unknown | Catalog only: Experimental community voting and skillset annotation userscript. |
| [Roxysu](https://github.com/Yon-Luc/Roxysu) ([record](../registry/resources/roxysu.json)) | documented | unknown | mania, unknown / lazer | unknown | Selected: Local practice analytics with a query language, mastery metrics and dynamic collections. |
| [score-inspector-extension](https://github.com/darkchii/score-inspector-extension) ([record](../registry/resources/lead-darkchii-score-inspector-extension.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Score profile visualization. |

## Practice Tools

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [anti-mindblock](https://github.com/shikkesorasim/anti-mindblock) ([record](../registry/resources/lead-shikkesorasim-anti-mindblock.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Display rotation workaround; efficacy and fairness not validated. |
| [Companella](https://github.com/leinadix/companella) ([record](../registry/resources/lead-leinadix-companella.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Mania practice workflow; README fetch failed. |
| [cosu-trainer](https://github.com/hwsmm/cosutrainer) ([record](../registry/resources/cosu-trainer.json)) | documented | unknown | unknown / stable | unknown | Selected: Linux CLI and GUI for editing local beatmap speed and difficulty. |
| [osu!trainer](https://github.com/FunOrange/osu-trainer) ([record](../registry/resources/osu-trainer.json)) | documented | unknown | std / unknown | unknown | Selected: Rapid difficulty and speed adjustments for making local training beatmaps. |
| [osu-AutoBeatmapConstructor](https://github.com/firedigger/osu-AutoBeatmapConstructor) ([record](../registry/resources/beatmap-constructor.json)) | documented | unknown | std / unknown | unknown | Selected: Configurable pattern-training beatmap generator that remaps selected sections of a base map. |
| [Strain (jonathah)](https://osu.ppy.sh/community/forums/topics/2236045?start=unread) ([record](../registry/resources/strain-tapping.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Standalone Windows tapping practice application measuring key rate, consistency, alternation and key balance. |
| [Tiramisu](https://osu.ppy.sh/community/forums/topics/2232086) ([record](../registry/resources/tiramisu.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Forum discovery lead; author thread not retrieved. |

## Motor Learning and Experimental Methods

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [osu! aim tool](https://github.com/abraker-osu/osu_aim_tool) ([record](../registry/resources/aim-tool.json)) | documented | experimental | std / unknown | MIT | Selected: Parameterized aim experiments with hit variance plotted against BPM and note distance. |
| [osu! coach Star-Scale IRT](https://github.com/DeMotione/osu-coach/blob/main/docs/star-scale-irt.md) ([record](../registry/resources/coach-irt.json)) | documented | experimental | std / unknown | MIT | Selected: Experimental skill measurement engine using item-response-theory-inspired rating and difficulty calibration. |
| [osu! Performance Analyzer](https://github.com/abraker-osu/osu-play-analyzer) ([record](../registry/resources/performance-analyzer.json)) | documented | experimental | std / unknown | MIT | Selected: Multi-replay pattern and motion analysis with HDF5 session storage and experimental task generation. |

## Mapping and Editing

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [AxerBot](https://github.com/hiviexd/axerbot) ([record](../registry/resources/lead-hiviexd-axerbot.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Discord bot with mapping and modding features. |
| [Bezier Approximation](https://github.com/OliBomby/Bezier-Approximation) ([record](../registry/resources/bezier-approx.json)) | documented | unknown | std / agnostic | unknown | Selected: Approximates arbitrary slider paths with a Bezier curve. |
| [Henkan](https://osu.ppy.sh/community/forums/topics/2216776) ([record](../registry/resources/henkan.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Forum discovery lead; author thread not retrieved. |
| [Image to Anchors](https://github.com/olibomby/image-to-anchors) ([record](../registry/resources/lead-olibomby-image-to-anchors.json)) | documented | unknown | std / agnostic | unknown | Selected: Transforms raster images or image sequences into slider anchor text for the osu! editor. |
| [LegacyEditorBeatmapPatcher](https://github.com/ppy/osu/blob/master/osu.Game/Screens/Edit/LegacyEditorBeatmapPatcher.cs) ([record](../registry/resources/editor-patcher.json)) | source-verified | not-archived | unknown / lazer | MIT | Selected: Official patcher applying differences between serialized legacy beatmap states to editor state. |
| [map-wizard](https://github.com/maotovisk/map-wizard) ([record](../registry/resources/map-wizard-legacy.json)) | documented | archived | std / agnostic | unknown | Catalog only: Cross-platform Tauri mapping utility prototype with hitsound copying and metadata management. |
| [Mapping Tools](https://github.com/OliBomby/Mapping_Tools) ([record](../registry/resources/mapping-tools.json)) | documented | unknown | unknown / unknown | unknown | Selected: Collection of beatmap editing, geometry, timing and hitsound transformation utilities. |
| [Mapset Verifier](https://github.com/Naxesss/MapsetVerifier) ([record](../registry/resources/mapset-verifier.json)) | documented | not-archived | unknown / stable, lazer | GPL-3.0 | Selected: Extensible beatmap QA application for quantifiable ranking and structural issues. |
| [MapWizard](https://github.com/maotovisk/MapWizard) ([record](../registry/resources/lead-maotovisk-mapwizard.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osu! Studio](https://github.com/sk1pti/osu_studio) ([record](../registry/resources/osu-studio.json)) | documented | not-archived | unknown / stable, lazer | MIT | Selected: Offline-oriented Windows mapping toolkit for file structure validation, map editing and rate/fragment transformations. |
| [osu-collaboration-bot](https://github.com/mappingtools/osu-collaboration-bot) ([record](../registry/resources/lead-mappingtools-osu-collaboration-bot.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Discord mapping collaboration bot that assigns beatmap sections and merges submitted parts. |
| [osu-map-analyzer (Novereem)](https://github.com/Novereem/osu-map-analyzer) ([record](../registry/resources/revision-analyzer.json)) | documented | unknown | std / agnostic | unknown | Selected: Browser-side comparison of beatmap revisions, strain timelines and mapping statistics. |
| [osu2itg](https://github.com/caseycapetola/osu2itg) ([record](../registry/resources/gh-resource-a23a56b01cea7249.json)) | documented | unknown | std / agnostic | unknown | Catalog only: Rust converter from osu!standard beatmaps to playable ITG charts. |
| [osucad](https://osucad.com/) ([record](../registry/resources/osucad.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Collaborative browser beatmap editor. |
| [Taiko Editor (Alchyr)](https://osu.ppy.sh/community/forums/topics/1373230) ([record](../registry/resources/alchyr-taiko-editor.json)) | documented | unknown | taiko / agnostic | unknown | Selected: External taiko editor with multi-difficulty editing, collaborative mapping and function-based SV generation. |

## Timing and Audio

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [BPM Timing Analyzer](https://github.com/tt-saku/bpm-timing-analyzer) ([record](../registry/resources/bpm-timing-analyzer.json)) | documented | unknown | agnostic / unknown | unknown | Selected: NumPy-based audio tempo estimation with support for BPM variation and osu TimingPoints output. |
| [echosu](https://github.com/notsoli/echosu) ([record](../registry/resources/gh-resource-310fe73efffbc63e.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: Copy samples and hitsounds between beatmaps including slider edges. |
| [hitsmith](https://github.com/nkzwsn/hitsmith) ([record](../registry/resources/gh-resource-1fa38a656c490390.json)) | documented | unknown | unknown / agnostic | MIT | Catalog only: Rust hitsound workstation. |
| [Hitsound Utilities](https://tools.osuck.net/tool/6b12f3d1f749530a03e89fcf) ([record](../registry/resources/hitsound-utilities.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Indexed directory entry: hitsound copying, mismatch detection, missing samples and late audio sample checks. |
| [osu-autotiming](https://github.com/Dekovner/osu-autotiming) ([record](../registry/resources/osu-autotiming.json)) | documented | unknown | agnostic / unknown | unknown | Selected: Audio-to-timing-point estimator handling tempo changes, offsets and metrical structure. |
| [Tempora](https://github.com/teamkongehund/Tempora) ([record](../registry/resources/tempora.json)) | documented | unknown | agnostic / unknown | unknown | Selected: GUI for aligning recordings with a variable-tempo metronome by editing timing points. |
| [Timing Analyzer](https://osu.ppy.sh/users/126198) ([record](../registry/resources/timing-analyzer.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: statementreply profile lists Timing Analyzer 0.32.4 and BPM/offset detection. |

## Skinning and Rendering

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [beatmap-viewer-web](https://github.com/fukutotojido/beatmap-viewer-web) ([record](../registry/resources/lead-fukutotojido-beatmap-viewer-web.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Browser map visualization. |
| [osu-preview](https://github.com/jerryzhu99/osu-preview) ([record](../registry/resources/lead-jerryzhu99-osu-preview.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Firefox and Chrome extension for beatmap gameplay previews. |
| [osuSkinChecker](https://github.com/RoanH/osuSkinChecker) ([record](../registry/resources/skin-checker.json)) | documented | unknown | unknown / unknown | unknown | Selected: Skin asset inventory, SD/HD image checks and animation-frame detection. |
| [OsuSkinMixer](https://github.com/rednir/OsuSkinMixer) ([record](../registry/resources/skin-mixer.json)) | documented | unknown | unknown / stable, lazer | unknown | Selected: Mixes individual skin elements and sounds through a graphical editor. |
| [SkinForge](https://github.com/RiaLnN/SkinForge) ([record](../registry/resources/gh-resource-47e078077dbd1419.json)) | documented | unknown | unknown / stable, lazer | MIT | Catalog only: Mix skins across stable and lazer; export OSK. |
| [storybrew](https://github.com/Damnae/storybrew) ([record](../registry/resources/storybrew.json)) | documented | unknown | agnostic / unknown | unknown | Selected: Scriptable storyboard editor with rapid preview of code and sprite changes. |

## Input Devices and Drivers

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [CustomFirmware](https://github.com/ReTablets/CustomFirmware) ([record](../registry/resources/lead-retablets-customfirmware.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [ic901_firmware_tool](https://github.com/xCuri0/ic901_firmware_tool) ([record](../registry/resources/lead-xcuri0-ic901-firmware-tool.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [OpenTabletDriver](https://github.com/OpenTabletDriver/OpenTabletDriver) ([record](../registry/resources/open-tablet-driver.json)) | documented | not-archived | agnostic / agnostic | LGPL-3.0 | Selected: Cross-platform user-mode tablet driver and configuration architecture for input-device research. |
| [osu-wacom-pen-toggle](https://github.com/Fikser0/osu-wacom-pen-toggle) ([record](../registry/resources/lead-fikser0-osu-wacom-pen-toggle.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osu-wacom-pen-toggle](https://github.com/lukecupr/osu-wacom-pen-toggle) ([record](../registry/resources/lead-lukecupr-osu-wacom-pen-toggle.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osuconfigs](https://osuconfigs.com/about) ([record](../registry/resources/osuconfigs.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Player setup histories and replay-derived metrics. |
| [tablet-xppen-deco-01-v3-ic903-firmware](https://github.com/alatasnova/tablet-xppen-deco-01-v3-ic903-firmware) ([record](../registry/resources/lead-alatasnova-tablet-xppen-deco-01-v3-ic903-firmware.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [tablet.ears.cat](https://github.com/catears124/tablet.ears.cat) ([record](../registry/resources/lead-catears124-tablet-ears-cat.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [tabletvit](https://files.shav.it/osu/tablet/) ([record](../registry/resources/tabletvit.json)) | documented | experimental | agnostic / agnostic | unknown | Catalog only: Author documentation for custom tablet firmware and hardware-specific report-rate and filtering options. |
| [wacom-tip-toggler-osu](https://github.com/Xyn0gen/wacom-tip-toggler-osu) ([record](../registry/resources/lead-xyn0gen-wacom-tip-toggler-osu.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [xppen-firmware](https://github.com/Sayrix/xppen-firmware) ([record](../registry/resources/lead-sayrix-xppen-firmware.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |

## Latency and Performance

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [O2Lazer audio sync diagnostics](https://github.com/sumiyuki727/O2Lazer/blob/master/docs/audio-sync-diagnostics.md) ([record](../registry/resources/o2lazer-audio.json)) | documented | historical | custom / lazer | unknown | Catalog only: Opt-in diagnostic instrumentation linking judgement, audio track and monotonic clocks across threads with bounded overhead. |
| [OSLTT](https://github.com/OSRTT/OSLTT) ([record](../registry/resources/osltt.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Open latency measurement project with desktop software, firmware and circuit diagram. |
| [osu-winello](https://github.com/nellokudo/osu-winello) ([record](../registry/resources/lead-nellokudo-osu-winello.json)) | documented | unknown | unknown / stable | unknown | Selected: Linux installer for osu!stable using patched wine-osu with optimization documentation. |
| [osu.Framework FramedClock](https://github.com/ppy/osu-framework/blob/master/osu.Framework/Timing/FramedClock.cs) ([record](../registry/resources/framed-clock.json)) | source-verified | not-archived | agnostic / lazer | MIT | Selected: Frame-sampled clock abstraction for interpreting timing observations and deterministic test scheduling. |
| [osutop](https://github.com/grish11/osutop) ([record](../registry/resources/osutop.json)) | documented | unknown | agnostic / lazer | unknown | Selected: Linux TUI for inspecting audio, OS and lazer latency-related settings. |
| [Perfetto Clock Sync](https://perfetto.dev/docs/concepts/clock-sync) ([record](../registry/resources/perfetto.json)) | documented | unknown | unknown / unknown | unknown | Selected: Multi-clock trace synchronization documentation for cross-layer latency experiments. |
| [PresentMon](https://github.com/GameTechDev/PresentMon) ([record](../registry/resources/presentmon.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Windows graphics performance instrumentation for CPU, GPU and display-frame timing. |
| [Rhythm Latency Tester](https://github.com/RULZOUR/rhythm-latency-tester) ([record](../registry/resources/rhythm-latency.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Tap-to-beat test estimating a behavioral timing offset. |

## Testing and Verification

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [ManiaCheck](https://github.com/mchecah/maniacheck) ([record](../registry/resources/lead-mchecah-maniacheck.json)) | documented | experimental | mania / agnostic | unknown | Catalog only: Mania-specific Mapset Verifier checks for long notes, stacked notes, columns and timing. |
| [Mapset Verifier custom checks](https://github.com/Naxesss/MapsetVerifier/blob/main/docs/CUSTOM_CHECKS.md) ([record](../registry/resources/mv-custom-checks.json)) | documented | not-archived | unknown / unknown | GPL-3.0 | Selected: Documented DLL extension interface for adding domain-specific beatmap validation rules. |
| [MVTaikoChecks](https://github.com/hiviexd/mvtaikochecks) ([record](../registry/resources/lead-hiviexd-mvtaikochecks.json)) | documented | archived | taiko / agnostic | unknown | Catalog only: Historical taiko-specific Mapset Verifier checks now integrated into the main verifier. |
| [osu-rs lazer-oracle](https://github.com/nevihub/osu-rs/blob/main/tools/lazer-oracle/README.md) ([record](../registry/resources/lazer-oracle.json)) | documented | experimental | std / lazer | MIT | Selected: Pinned official assemblies execute headless ReplayPlayer, prepared objects, hitsounds and per-judgement score/health traces; fixture and golden generation. |
| [osu-rs PORT-CHECKLIST](https://github.com/nevihub/osu-rs/blob/main/docs/PORT-CHECKLIST.md) ([record](../registry/resources/osu-rs-checklist.json)) | documented | experimental | std / alternative | unknown | Selected: Port coverage checklist reports 212 of 264 in-scope rows PROVEN under its own golden-test definition. |
| [Tapweave implementation status](https://github.com/Martin-Karsten/tapweave/blob/main/docs/status.md) ([record](../registry/resources/tapweave-status.json)) | documented | experimental | std / alternative | unknown | Selected: Implementation status tracks scoped upstream compatibility gates and explicit remaining acceptance gaps. |
| [Tapweave Reference Host](https://github.com/Martin-Karsten/tapweave/blob/main/engine/reference-host/README.md) ([record](../registry/resources/tapweave-reference.json)) | documented | experimental | std / lazer | MIT | Selected: Pinned upstream source host for decoder, prepared geometry, controlled frame schedules, gameplay and semantic differential testing. |
| [TestSceneLegacyHitPolicy](https://github.com/ppy/osu/blob/master/osu.Game.Rulesets.Osu.Tests/TestSceneLegacyHitPolicy.cs) ([record](../registry/resources/legacy-hit-policy-tests.json)) | source-verified | not-archived | std / lazer | MIT | Selected: Upstream replay-fixture tests for legacy hit policy and notelock behavior. |

## Storage and Library Management

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [batch-beatmap-downloader](https://github.com/nzbasic/batch-beatmap-downloader) ([record](../registry/resources/lead-nzbasic-batch-beatmap-downloader.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Historical collection pipeline; do not use for unauthorized bulk downloads. |
| [CollectionManager](https://github.com/Piotrekol/CollectionManager) ([record](../registry/resources/collection-manager.json)) | documented | unknown | unknown / stable | unknown | Selected: Creates, edits and exports beatmap collections for library-management workflows. |
| [Hinamizawa mirror](https://mirror.hinamizawa.ai/docs/osu-file) ([record](../registry/resources/hinamizawa.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Documented MD5-based lookup of historical revisions. |
| [lazer2stable](https://github.com/RiaLnN/lazer2stable) ([record](../registry/resources/gh-resource-f1300134db764133.json)) | documented | unknown | unknown / stable, lazer | MIT | Catalog only: Export local lazer beatmaps and skins into stable. |
| [osu!Collector](https://osucollector.com/) ([record](../registry/resources/osu-collector.json)) | documented | unknown | all / agnostic | unknown | Selected: Community-authored beatmap collections for map discovery and collection research. |
| [osu-collection-downloader](https://github.com/Yaetrna/osu-collection-downloader) ([record](../registry/resources/gh-resource-f10e782e8ae89bc6.json)) | documented | unknown | unknown / stable | unknown | Catalog only: Rust CLI for OSDB and collection.db parsing and stable collection merge with backups. |
| [osu-collector-lazer](https://github.com/X4vi3/osu-collector-lazer) ([record](../registry/resources/gh-resource-935769e15f3c4b4b.json)) | documented | unknown | unknown / lazer | MIT | Catalog only: Filter collection difficulties and import to lazer. |
| [osu-db](https://docs.rs/osu-db/latest/osu_db/) ([record](../registry/resources/osu-db.json)) | documented | unknown | unknown / stable | unknown | Selected: Rust parser and serializer for stable binary databases, collections, scores and replays. |
| [osu-linux-launcher](https://github.com/tmokenc/osu-linux-launcher) ([record](../registry/resources/gh-resource-4765a5a0710bf0a3.json)) | documented | unknown | unknown / lazer | unknown | Catalog only: Rust launcher with automatic release checks for osu!lazer on Linux. |
| [osu-local-profiles attempt recovery](https://github.com/jonathant09/osu-local-profiles/blob/main/CHANGELOG.md) ([record](../registry/resources/attempt-log-recovery.json)) | documented | not-archived | all / lazer | AGPL-3.0 | Selected: Session-log ingestion recovers the existence of incomplete attempts not represented by saved replay files. |
| [osu-song-manager](https://github.com/useruuuu925/osu-song-manager) ([record](../registry/resources/gh-resource-825a758b8d289d2c.json)) | documented | unknown | unknown / stable, lazer | unknown | Catalog only: Cross-format library management and duplicate detection. |
| [osu-updater](https://github.com/Dorkreamer/osu-updater) ([record](../registry/resources/gh-resource-5d1577e86d54f886.json)) | documented | archived | unknown / lazer | unknown | Catalog only: Linux AppImage launcher and updater using the official osu! release feed. |
| [osu_helper_script](https://github.com/Curstantine/osu_helper_script) ([record](../registry/resources/gh-resource-d45bf9f060336232.json)) | documented | unknown | unknown / lazer | unknown | Catalog only: Linux utility for installing updating and removing specific lazer releases and generating desktop entries. |
| [osu_lazer_dedupe](https://github.com/Ohdmire/osu_lazer_dedupe) ([record](../registry/resources/gh-resource-2dfb7e0dce25497e.json)) | documented | unknown | unknown / stable, lazer | MIT | Catalog only: Hard-link deduplication of stable and lazer storage. |
| [osulazer-collection-view](https://github.com/xuan-yuan159/osulazer-collection-view) ([record](../registry/resources/gh-resource-001b82207700d48d.json)) | documented | unknown | unknown / lazer | unknown | Catalog only: Rust Realm reader and collection export. |
| [ovc](https://ryoon.moe/blog/ovc/) ([record](../registry/resources/ovc.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Indexed product description: Git-based beatmap snapshots/diff/restore. |
| [TcNo osu Cleaner](https://github.com/tcnoco/tcno-osu-cleaner) ([record](../registry/resources/lead-tcnoco-tcno-osu-cleaner.json)) | documented | unknown | unknown / stable | unknown | Selected: C# tool to remove or move selected unused beatmap assets. |

## Datasets and Research Artifacts

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [CM3P-Embeddings-244K](https://huggingface.co/datasets/OliBomby/CM3P-Embeddings-244K) ([record](../registry/resources/cm3p-dataset.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: Published Parquet dataset card for precomputed CM3P embeddings. |
| [osu!3k](https://github.com/catears124/osu-3k) ([record](../registry/resources/osu3k.json)) | documented | unknown | unknown / unknown | unknown | Catalog only: Dataset description linking replay, rendered video and metadata for 3000 plays. |
| [osu2017](https://github.com/instr3/osu-dataset) ([record](../registry/resources/osu2017.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Frozen beat, chord and key annotation benchmark covering 142 tracks. |
| [Osu2MIR / osu2beat2025](https://github.com/ziyunliu4444/osu2mir) ([record](../registry/resources/osu2mir.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Beat and downbeat annotation extraction pipeline and curated subset for music-information-retrieval research. |
| [project-riz/osu-beatmaps](https://huggingface.co/datasets/project-riz/osu-beatmaps) ([record](../registry/resources/project-riz-dataset.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: Documented corpus of audio paired with embedded beatmap charts and metadata. |

## Networking and Multiplayer

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [bancho.js](https://github.com/ThePooN/bancho.js) ([record](../registry/resources/bancho-js.json)) | documented | unknown | unknown / unknown | unknown | Selected: Bancho IRC library for chat and authorized multiplayer lobby administration. |
| [BanchoMultiplayerBot](https://github.com/matte-ek/banchomultiplayerbot) ([record](../registry/resources/lead-matte-ek-banchomultiplayerbot.json)) | documented | unknown | unknown / agnostic | unknown | Selected: C# host rotation bot built on BanchoSharp, osu.NET and rosu-pp. |
| [BanchoSharp](https://github.com/hburn7/BanchoSharp) ([record](../registry/resources/bancho-sharp.json)) | documented | unknown | unknown / unknown | unknown | Selected: C# Bancho IRC client with events and multiplayer administration support. |
| [freedom dive](https://github.com/HelloYeew/freedom-dive) ([record](../registry/resources/lead-helloyeew-freedom-dive.json)) | documented | historical | custom / alternative | unknown | Catalog only: Historical community server support code for custom ruleset score submission. |
| [osu-ahr](https://github.com/meowhal/osu-ahr) ([record](../registry/resources/lead-meowhal-osu-ahr.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Multiplayer host rotation implemented as a player queue with voting. |
| [osu-lazer-room-bot](https://github.com/JacksonChen666/osu-lazer-room-bot) ([record](../registry/resources/gh-resource-8be4e6eefde43bdf.json)) | documented | archived | unknown / lazer | unknown | Catalog only: Bot for hosting public lazer rooms with automatic match starts and playlist difficulty limits. |
| [osu-server-spectator](https://github.com/ppy/osu-server-spectator) ([record](../registry/resources/spectator-server.json)) | documented | not-archived | unknown / lazer | MIT | Selected: Official server implementation for transporting spectator data between clients. |

## Tournament Tools

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [bracket.json generator](https://github.com/rrailgun/bracket.json-generator) ([record](../registry/resources/bracket-editor.json)) | documented | unknown | unknown / lazer, tourney | unknown | Selected: Generates and updates the lazer tournament client's bracket configuration. |
| [Brigitta](https://github.com/hburn7/brigitta) ([record](../registry/resources/lead-hburn7-brigitta.json)) | documented | historical | unknown / tourney | unknown | Selected: IRC client designed for osu! tournament referees with documented .NET 9 runtime. |
| [Community Tournament Tracker](https://github.com/Hiviexd/tournament-tracker) ([record](../registry/resources/tournament-tracker.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Tournament correspondence service with a documented API and mappool compliance workflow. |
| [Cosette Lite](https://github.com/miraisubject/cosette-lite) ([record](../registry/resources/lead-miraisubject-cosette-lite.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Tournament automation candidate. |
| [hen-referee-server](https://github.com/mariopaath23/hen-referee-server) ([record](../registry/resources/lead-mariopaath23-hen-referee-server.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [Lazer qualifier bracket generator](https://github.com/DRCallaghan/osu-lazer-qualifier-results-bracket-generator) ([record](../registry/resources/qualifier-brackets.json)) | documented | unknown | unknown / tourney, lazer | unknown | Selected: Generates bracket.json for the lazer tournament client from qualifier results. |
| [Mappool Compliance API](https://tcomm.hivie.tn/mappool-compliance) ([record](../registry/resources/pool-compliance-api.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Content permission check for tournament maps. |
| [Mappool Compliance Checker](https://github.com/hburn7/mappool-compliance-checker) ([record](../registry/resources/mappool-checker.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Checks proposed tournament map pools against official content-usage conditions. |
| [o!TR processor](https://github.com/osu-tournament-rating/otr-processor) ([record](../registry/resources/otr-processor.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: Rust Plackett-Luce rating engine for historical osu! tournament data. |
| [o!TR replay](https://github.com/osu-tournament-rating/otr-replay) ([record](../registry/resources/otr-replay.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: Reproduces historical tournament ratings using timestamped database replicas and processor releases. |
| [osu-api-proxy](https://github.com/osu-community-tournaments/osu-api-proxy) ([record](../registry/resources/lead-osu-community-tournaments-osu-api-proxy.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Tournament API integration; verify permission and rate controls. |
| [pickban.gg](https://jasonyue.ca/projects/pickban-gg) ([record](../registry/resources/pickban.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Win prediction, calibration, worst-case lineup search. |
| [play-osu-lazer-mm-engine](https://github.com/crIDax/play-osu-lazer-mm-engine) ([record](../registry/resources/lead-cridax-play-osu-lazer-mm-engine.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [Tosurnament](https://github.com/spartanplume/tosurnament) ([record](../registry/resources/lead-spartanplume-tosurnament.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Discord bot for tournament spreadsheet coordination. |
| [VCL gosumemory overlay](https://github.com/vncommunityleague/vcl-tournament-overlay-gosumemory) ([record](../registry/resources/lead-vncommunityleague-vcl-tournament-overlay-gosumemory.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Tournament broadcast integration. |
| [VCL overlay](https://github.com/vncommunityleague/vcl-overlay) ([record](../registry/resources/lead-vncommunityleague-vcl-overlay.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Tournament broadcast template. |
| [VCL tosu overlay](https://github.com/vncommunityleague/vcl-tournament-overlay-tosu) ([record](../registry/resources/lead-vncommunityleague-vcl-tournament-overlay-tosu.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Tournament broadcast integration. |

## Streaming and Video Production

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [aiordr](https://github.com/niceaesth/aiordr) ([record](../registry/resources/lead-niceaesth-aiordr.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Replay recording API wrapper. |
| [bongocat-osu](https://github.com/kuroni/bongocat-osu) ([record](../registry/resources/lead-kuroni-bongocat-osu.json)) | documented | unknown | agnostic / agnostic | unknown | Catalog only: C++ customizable Bongo Cat overlay with smooth animation and a documented Linux port. |
| [danser-go](https://github.com/Wieku/danser-go) ([record](../registry/resources/danser.json)) | documented | unknown | std / stable, lazer | unknown | Selected: GUI and CLI visualizer that can render standard replays to video. |
| [gosumemory](https://github.com/l3lackshark/gosumemory) ([record](../registry/resources/lead-l3lackshark-gosumemory.json)) | documented | historical | unknown / stable | unknown | Catalog only: Historical Windows/Linux osu! telemetry and overlay backend. |
| [JKPS](https://github.com/tonetfal/jkps) ([record](../registry/resources/lead-tonetfal-jkps.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Configurable keyboard and mouse state, key-rate and BPM display for rhythm games. |
| [Mania-Replay-Master](https://github.com/sortedcord/Mania-Replay-Master) ([record](../registry/resources/lead-sortedcord-mania-replay-master.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [mania2mp4](https://github.com/Flezzonkeys/mania2mp4) ([record](../registry/resources/lead-flezzonkeys-mania2mp4.json)) | documented | not-archived | mania / stable | MIT | Selected: Linux mania replay video rendering with stable ScoreV1 rejudgement and recorded-count comparison. |
| [ManiaReplayRenderer](https://github.com/longnguyen2004/ManiaReplayRenderer) ([record](../registry/resources/lead-longnguyen2004-maniareplayrenderer.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [Miru Renderer](https://osu.ppy.sh/community/forums/topics/2202714) ([record](../registry/resources/miru-renderer.json)) | documented | unknown | mania / stable, lazer | unknown | Selected: Web osu!mania replay video renderer with skin and HUD customization and optional desktop uploader. |
| [o!rdr](https://ordr.issou.best/) ([record](../registry/resources/ordr.json)) | discovered | unknown | unknown / agnostic | unknown | Catalog only: Discovery lead: hosted replay rendering. |
| [omrdr](https://github.com/hepbep/omrdr) ([record](../registry/resources/lead-hepbep-omrdr.json)) | documented | unknown | mania / unknown | unknown | Selected: Local mania replay-to-video application with configurable scroll speed and judgement overlays. |
| [osr2mp4](https://github.com/uyitroa/osr2mp4-app) ([record](../registry/resources/lead-uyitroa-osr2mp4-app.json)) | documented | historical | std / stable | unknown | Selected: GUI wrapper for osr2mp4-core replay video conversion. |
| [osr2mp4-core](https://github.com/uyitroa/osr2mp4-core) ([record](../registry/resources/osr2mp4-core.json)) | documented | historical | std / stable | unknown | Selected: Underlying replay video converter linked by osr2mp4-app, with Cython curve and FFmpeg writer extensions. |
| [osu-lazer-presence](https://github.com/RiaLnN/osu-lazer-presence) ([record](../registry/resources/gh-resource-e8e601bf8933af19.json)) | documented | unknown | unknown / lazer | unknown | Catalog only: Linux Hyprland window-title based Discord Rich Presence for osu!lazer. |
| [osu-mania-renderer](https://github.com/devdrx/osu-mania-renderer) ([record](../registry/resources/lead-devdrx-osu-mania-renderer.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osu-mania-replay-renderer (Nico69)](https://github.com/Nico69Lmao/osu-mania-replay-renderer) ([record](../registry/resources/lead-nico69lmao-osu-mania-replay-renderer.json)) | documented | experimental | mania / unknown | unknown | Selected: GPU-first local mania replay rendering with OpenGL and hardware video encoding when available. |
| [osu-map-render](https://github.com/northgreen/osu-map-render) ([record](../registry/resources/lead-northgreen-osu-map-render.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Repository surfaced by capability search; inspect primary source before use. |
| [osukps](https://github.com/yugecin/osukps) ([record](../registry/resources/lead-yugecin-osukps.json)) | documented | unknown | agnostic / agnostic | MIT | Catalog only: Configurable keystate and key-rate display for rhythm games. |
| [StreamCompanion](https://github.com/Piotrekol/StreamCompanion) ([record](../registry/resources/streamcompanion.json)) | documented | unknown | unknown / unknown | unknown | Selected: Broadcast overlay infrastructure for score, map metadata and key counters. |
| [tosu](https://github.com/tosuapp/tosu) ([record](../registry/resources/tosu.json)) | documented | unknown | unknown / stable, lazer, tourney | unknown | Selected: Local broadcast telemetry and overlay compatibility for stable, lazer and tourney clients. |

## Developer Libraries and SDKs

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [@haruhimemoe/osu](https://github.com/haruhimemoe/osu) ([record](../registry/resources/haruhime-osu.json)) | documented | unknown | unknown / stable, lazer | unknown | Selected: TypeScript schemas, API client, replay header decoder and tournament bracket helpers. |
| [aiosu](https://pypi.org/project/aiosu/) ([record](../registry/resources/aiosu.json)) | documented | unknown | unknown / agnostic | GPL-3.0-or-later | Selected: Asynchronous Python client for osu! API v1 and v2. |
| [Bathbot](https://github.com/MaxOhn/Bathbot) ([record](../registry/resources/bathbot.json)) | documented | unknown | unknown / unknown | unknown | Selected: Open bot implementation with score queries, tracking and comparison workflows. |
| [Mapping Tools Core](https://github.com/OliBomby/Mapping_Tools_Core) ([record](../registry/resources/mapping-tools-core.json)) | documented | unknown | unknown / unknown | unknown | Selected: Reusable C# core behind Mapping Tools, published as MappingTools.Core. |
| [MappingTools.Core (NuGet)](https://www.nuget.org/packages/MappingTools.Core/) ([record](../registry/resources/mapping-tools-nuget.json)) | documented | unknown | unknown / agnostic | unknown | Catalog only: Mapping Tools Core published NuGet package targeting .NET 8 with audio utility dependencies. |
| [node-osu](https://github.com/brussell98/node-osu) ([record](../registry/resources/lead-brussell98-node-osu.json)) | documented | historical | unknown / agnostic | unknown | Catalog only: Node.js wrapper for osu! API v1. |
| [ossapi](https://pypi.org/project/ossapi/) ([record](../registry/resources/ossapi.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Python API wrapper with synchronous and asynchronous API v2 clients and legacy API support. |
| [osu-api-extended](https://github.com/cyperdark/osu-api-extended) ([record](../registry/resources/osu-api-extended.json)) | documented | unknown | unknown / unknown | unknown | Selected: TypeScript wrapper covering osu! API v1 and v2 endpoints. |
| [osu-classes](https://github.com/kionell/osu-classes) ([record](../registry/resources/osu-classes.json)) | documented | unknown | unknown / lazer | unknown | Selected: Shared TypeScript class structure, interfaces and utilities for game-related libraries. |
| [osu-subdivide-nations](https://github.com/cavitedev/osu-subdivide-nations) ([record](../registry/resources/lead-cavitedev-osu-subdivide-nations.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Website regional metadata extension. |
| [osu.NET](https://github.com/minisbett/osu.NET) ([record](../registry/resources/osu-dotnet.json)) | documented | unknown | unknown / agnostic | LGPL-3.0 | Selected: C# osu! API v2 wrapper supporting public-scope endpoints and .NET hosting integration. |
| [osu.py](https://github.com/sawshadev/osu.py) ([record](../registry/resources/lead-sawshadev-osu-py.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Async Python API wrapper. |
| [osu.py (Sheepposu)](https://pypi.org/project/osu.py/) ([record](../registry/resources/osu-py-sheepposu.json)) | documented | unknown | unknown / agnostic | MIT | Selected: Python osu! API v2 wrapper providing sync/async clients, token refresh and rate-limit handling. |
| [osuplus](https://github.com/limjeck/osuplus) ([record](../registry/resources/lead-limjeck-osuplus.json)) | documented | historical | unknown / agnostic | unknown | Catalog only: Historical osu! website enhancements for leaderboard filtering and PP display. |
| [OsuSharp](https://github.com/kiritsu/osusharp) ([record](../registry/resources/lead-kiritsu-osusharp.json)) | documented | unknown | unknown / agnostic | unknown | Selected: C# API wrapper distributed via NuGet with .NET 6 support documented. |
| [passport-osu](https://github.com/miraisubject/passport-osu) ([record](../registry/resources/lead-miraisubject-passport-osu.json)) | documented | discontinued | agnostic / agnostic | MIT | Catalog only: Passport OAuth 2.0 authentication strategy for osu!. |
| [ppy.osu.Game (NuGet)](https://www.nuget.org/packages/ppy.osu.Game/) ([record](../registry/resources/nuget-game.json)) | documented | unknown | all / lazer | MIT | Selected: Official packaged game assembly for building reference hosts and compatible research tooling. |
| [ProcessMemoryDataFinder](https://github.com/piotrekol/processmemorydatafinder) ([record](../registry/resources/lead-piotrekol-processmemorydatafinder.json)) | documented | unknown | agnostic / unknown | GPL-3.0 | Catalog only: Generic Windows process-memory inspection library used in osu! telemetry projects. |
| [rosu (API v1)](https://github.com/maxohn/rosu) ([record](../registry/resources/lead-maxohn-rosu.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Legacy Rust API client. |
| [rosu-v2](https://github.com/MaxOhn/rosu-v2) ([record](../registry/resources/rosu-v2.json)) | documented | unknown | unknown / unknown | unknown | Selected: Rust client for osu! API v2 with typed access to online metadata. |

## Papers and Research

| Resource | Verification | State | Rulesets / clients | Code license | Scope |
| --- | --- | --- | --- | --- | --- |
| [Chinese awesome-osu list](https://github.com/osu-translate-zh/awesome-osu) ([record](../registry/resources/lead-osu-translate-zh-awesome-osu.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Discovery lead: Cross-language discovery seed. |
| [Delta Debugging](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/) ([record](../registry/resources/delta-debugging.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Delta debugging of failure-inducing input. |
| [GOCT (ISMIR 2023)](https://github.com/stet-stet/goct_ismir2023) ([record](../registry/resources/goct.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Code accompanying beat-aligned spectrogram-to-sequence chart generation research. |
| [Investigating Osu! (2026)](https://hdl.handle.net/10012/23782) ([record](../registry/resources/waterloo-input.json)) | documented | unknown | unknown / agnostic | unknown | Selected: University thesis reporting interviews with community members about spatiotemporal input demands, devices and strategies. |
| [JAIST adaptive practice thesis](https://hdl.handle.net/10119/15957) ([record](../registry/resources/jaist-adaptive.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: 2019 thesis: adaptive rhythm-game practice; small study and desired control comparison not completed. |
| [Learning versus Performance](https://www.psychologicalscience.org/journals/perspectives/1745691615569000/) ([record](../registry/resources/learning-paper.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Performance and durable learning can diverge. |
| [MIREX 2026 Rhythm Game Chart Generation](https://music-ir.org/mirex/wiki/2026%3ARhythm_Game_Chart_Generation) ([record](../registry/resources/mirex-chart.json)) | documented | unknown | unknown / agnostic | unknown | Selected: Task bibliography and research entry point for comparing rhythm-game chart generators. |
| [OpenLDAT paper](https://sid.onlinelibrary.wiley.com/doi/full/10.1002/jsid.1104) ([record](../registry/resources/openldat.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Physical end-to-end latency measurement. |
| [Osu2MIR (2025)](https://arxiv.org/abs/2509.12667) ([record](../registry/resources/osu2mir-paper.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Paper on extracting beat and downbeat annotations from community-authored osu! charts. |
| [Procedural Content Generation of Rhythm Games Using Deep Learning Methods (2019)](https://hdl.handle.net/10119/18205) ([record](../registry/resources/jaist-pcg.json)) | documented | unknown | mania / agnostic | unknown | Selected: Research on fuzzy labels and C-BLSTM for music-to-four-key rhythm-game content generation. |
| [QUEST+](https://pubmed.ncbi.nlm.nih.gov/28355623/) ([record](../registry/resources/quest-plus.json)) | discovered | unknown | unknown / unknown | unknown | Catalog only: Bayesian multidimensional adaptive psychophysics. |
| [Tachyon (2020)](https://doi.org/10.1109/CENIM51130.2020.9297913) ([record](../registry/resources/tachyon-paper.json)) | documented | unknown | agnostic / agnostic | unknown | Selected: Research prototype using osu.Framework and BASS for automatic rhythm-game beatmap generation. |
| [TaikoNation V1](https://github.com/emily-halina/TaikoNationV1) ([record](../registry/resources/taikonation.json)) | documented | experimental | taiko / agnostic | unknown | Catalog only: Taiko chart-generation research code, identified in the MIREX task bibliography. |
