# Awesome Osu! Developer and Research Resources [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Curated resources for developing and studying the osu! ecosystem, with an emphasis on reusable implementations and offline research.

178 selected resources across 25 categories. See the [complete discovery catalog](docs/catalog.md), [machine-readable index](docs/catalog-index.json), [coverage and evidence policy](docs/coverage.md), and [index usage examples](docs/usage.md).

**Registry 1.0.0-rc.2.** Open the generated `site/catalog.html` directly in a browser (offline), or serve [the static catalog](site/index.html) with `python -m http.server 8000 --bind 127.0.0.1` (then open `http://127.0.0.1:8000/site/`), or `node scripts/osu-index.mjs search replay`. See [public repository operations](docs/operations.md), [quality gates](docs/research/release-validation-rc2.md) and the [architecture RFC](docs/architecture/registry-v3.md). Not a certified census or LLM-verified release.

Quick start: `python -m pip install -r requirements-dev.txt`, `python scripts/catalog.py check`, `node scripts/osu-index.mjs coverage`. To update: `python scripts/maintenance.py discover --budget 20` and `python scripts/maintenance.py refresh --budget 60`, review the candidate ledger, then `python scripts/catalog.py build` and `python scripts/catalog.py check`. See the usage guide linked above for exact query plans, test commands and network limitations.

Selection means documented technical relevance, not independent execution, endorsement, maintenance assurance, or permission to reuse. Experimental and historical entries are explicitly marked. Use alternative clients and input experiments only in isolated offline environments; broadcasting integrations must not give competitive assistance.

## Contents

- [Official Projects](#official-projects)
- [Game Engines and Alternative Clients](#game-engines-and-alternative-clients)
- [Custom Rulesets](#custom-rulesets)
- [Parsers and Serialization](#parsers-and-serialization)
- [Difficulty and Performance](#difficulty-and-performance)
- [Replay Analysis and Simulation](#replay-analysis-and-simulation)
- [Pattern Recognition and Retrieval](#pattern-recognition-and-retrieval)
- [Machine Learning and Foundation Models](#machine-learning-and-foundation-models)
- [Generative Modeling](#generative-modeling)
- [Player Modeling and Coaching](#player-modeling-and-coaching)
- [Practice Tools](#practice-tools)
- [Motor Learning and Experimental Methods](#motor-learning-and-experimental-methods)
- [Mapping and Editing](#mapping-and-editing)
- [Timing and Audio](#timing-and-audio)
- [Skinning and Rendering](#skinning-and-rendering)
- [Input Devices and Drivers](#input-devices-and-drivers)
- [Latency and Performance](#latency-and-performance)
- [Testing and Verification](#testing-and-verification)
- [Storage and Library Management](#storage-and-library-management)
- [Datasets and Research Artifacts](#datasets-and-research-artifacts)
- [Networking and Multiplayer](#networking-and-multiplayer)
- [Tournament Tools](#tournament-tools)
- [Streaming and Video Production](#streaming-and-video-production)
- [Developer Libraries and SDKs](#developer-libraries-and-sdks)
- [Papers and Research](#papers-and-research)

## Official Projects

- [osu! API v2](https://osu.ppy.sh/docs/) - Official OAuth and API endpoint documentation for permitted metadata integrations.
- [osu! file formats](https://osu.ppy.sh/wiki/en/Client/File_formats) - Official entry point for beatmap, storyboard, replay and archive format specifications.
- [osu!lazer](https://github.com/ppy/osu) - Reference game implementation for gameplay, difficulty, beatmap processing and custom rulesets.
- [osu!wiki](https://github.com/ppy/osu-wiki) - Community-maintained game documentation, terminology and format specifications.
- [osu-resources](https://github.com/ppy/osu-resources) - Official game asset package used by lazer, useful for reference rendering and audio experiments.
- [osu-web](https://github.com/ppy/osu-web) - Website implementation for studying beatmap metadata, score APIs and community workflows.
- [osu.Framework](https://github.com/ppy/osu-framework) - Reusable C# game framework and upstream reference for input, graphics, audio and visual testing.

## Game Engines and Alternative Clients

- [McOsu](https://store.steampowered.com/app/607260/McOsu/) - Offline standard practice client with difficulty overrides, section seeking and first-person or VR modes.
- [osu! Practice Fork](https://github.com/Tiki2TGT/osu-practice-vibecode) - Experimental lazer fork adding persistent checkpoints, preroll, seeking and rapid retries. (Experimental.)
- [osu-rs](https://github.com/nevihub/osu-rs) - Rust standard practice client with upstream-oriented semantics and an accompanying compatibility oracle. (Experimental.)
- [Tapweave](https://github.com/Martin-Karsten/tapweave) - Odin and WebAssembly standard-compatible browser engine with pinned upstream validation. (Experimental.)

## Custom Rulesets

- [BmsRuleset](https://github.com/QingQiz/BmsRuleset) - Ruleset for BMS-family chart formats with single-play and double-play layouts. (Experimental.)
- [FPSosu](https://github.com/theokrueger/FPSosu) - Custom ruleset projecting standard beatmaps into a first-person aiming task.
- [gamebosu](https://github.com/Game4all/gamebosu) - Proof of concept embedding a playable Game Boy within lazer to demonstrate framework capabilities. (Experimental.)
- [hishigata](https://github.com/LumpBloom7/hishigata) - Custom ruleset based on Project Rhombus. (Experimental.)
- [pippidon](https://github.com/jorolf/pippidon) - Example custom ruleset project for studying lazer extension architecture. (Historical reference.)
- [rush](https://github.com/Beamographic/rush) - Muse Dash-inspired custom ruleset prototype for lazer. (Experimental.)
- [sentakki](https://github.com/LumpBloom7/sentakki) - Maimai-inspired custom ruleset with dedicated gameplay and editing examples.

## Parsers and Serialization

- [LegacyScoreDecoder](https://github.com/ppy/osu/blob/master/osu.Game/Scoring/Legacy/LegacyScoreDecoder.cs) - Official version-aware replay decoder with beatmap hash resolution and legacy score semantics.
- [osr-parser](https://github.com/SailorSnoW/osr-parser) - Rust library for reading and writing osu! score replay files following the documented OSR format.
- [osr-rs](https://github.com/remeliah/osr-rs) - Rust reader and writer for stable and lazer replay files including compressed input, score and lifebar data.
- [osrparse](https://github.com/kszlim/osu-replay-parser) - Python reader and writer for OSR replay data and compressed input streams.
- [osu-beatmap-parser (SailorSnoW)](https://github.com/SailorSnoW/osu-beatmap-parser) - Rust beatmap reader and writer with documented BeatmapLevel manipulation API.
- [osu-parsers](https://github.com/kionell/osu-parsers) - Browser-compatible TypeScript encoders and decoders derived from lazer, including replay LZMA handling.
- [osu_replay_parser](https://github.com/LarsBollmann/osu_replay_parser) - Pure Rust replay parser with a byte-buffer API and no declared system dependencies.
- [osuparse](https://github.com/eltrufas/osuparse) - Rust crate for parsing osu! beatmap files with a parse_beatmap string API. (Historical reference.)
- [OsuParsers](https://github.com/mrflashstudio/OsuParsers) - C# readers for beatmaps, storyboards, replays and database formats.
- [OsuReplayParser (epsilorne)](https://github.com/epsilorne/OsuReplayParser) - C# .NET 8 OSR reader exposing replay metadata, mods and frames.
- [rosu-map](https://github.com/MaxOhn/rosu-map) - Rust beatmap encoder and decoder with a DecodeBeatmap trait for selective section parsing.
- [slider](https://pypi.org/project/slider/) - Python utilities for manipulating osu! files and data.

## Difficulty and Performance

- [Difficulty Attribute Service](https://github.com/SunnyCord/DifficultyAttributeService) - HTTP difficulty attribute service using lazer and Redis with osu! APIv2-style responses.
- [oppai-ng](https://github.com/francesco149/oppai-ng) - C89 difficulty and performance calculator, including experimental taiko support. (Historical reference.)
- [osu-catch-stable](https://github.com/kionell/osu-catch-stable) - TypeScript port of catch conversion, mod application and difficulty/performance calculations based on lazer source.
- [osu-difficulty-calculator](https://github.com/ppy/osu-difficulty-calculator) - Official osu! difficulty calculation server with backend integration.
- [osu-mania-stable](https://github.com/kionell/osu-mania-stable) - TypeScript port of mania conversion, mod application and difficulty/performance calculations based on lazer source.
- [osu-pp-calculator](https://github.com/kionell/osu-pp-calculator) - TypeScript calculation library with custom clock rate, beatmap strain and replay simulation outputs.
- [osu-standard-stable](https://github.com/kionell/osu-standard-stable) - TypeScript port of standard conversion, mod application and difficulty/performance calculations based on lazer source.
- [osu-strain](https://github.com/jamuwu/osu-strain) - Chunked aim and speed strain extraction using pyttanko. (Historical reference.)
- [osu-taiko-stable](https://github.com/kionell/osu-taiko-stable) - TypeScript port of taiko conversion, mod application and difficulty/performance calculations based on lazer source.
- [osu-tools](https://github.com/ppy/osu-tools) - Official command-line difficulty and performance tooling for reference calculations.
- [perfcho.pp](https://github.com/TrueRou/perfcho.pp) - HTTP difficulty and PP calculator using pinned official lazer ruleset packages with mod settings and classic score migration.
- [rosu-pp](https://github.com/MaxOhn/rosu-pp) - Rust port of upstream difficulty and performance calculations for all four game modes.
- [rosu-pp-js](https://github.com/MaxOhn/rosu-pp-js) - WebAssembly bindings to rosu-pp for JavaScript and browser-side difficulty calculations.
- [rosu-pp-py](https://github.com/MaxOhn/rosu-pp-py) - PyO3 bindings exposing rosu-pp calculators to Python data-analysis workflows.

## Replay Analysis and Simulation

- [Circleguard](https://github.com/circleguard/circleguard) - Offline replay viewer and integrity-analysis toolkit for inspecting recorded play.
- [mania-replay-renderer (Speechless)](https://github.com/Speechless-10308/mania-replay-renderer) - Browser-side native mania replay decoding, rejudgement and rendering for stable and lazer.
- [OSRA](https://github.com/NeekoVN/osra) - Browser-side replay telemetry including aim/tap desynchronization, cursor kinematics and timing distributions.
- [osu! Miss Analyzer](https://github.com/theregoesmysanity/osumissanalyzer) - Interactive visualization of misses from replay and matching beatmap files. (Historical reference.)
- [osu-aim-analyzer](https://github.com/rgbeing/osu-aim-analyzer) - Replay analysis using linear regression to investigate spatial aim error and tablet-range rotation.
- [osu-critique](https://github.com/ranelb/osu-critique) - Local per-object replay metrics with spatial and temporal error, pattern classification and validation gates.
- [osu_analysis](https://github.com/abraker-osu/osu_analysis) - Pandas-oriented Python library for beatmap, replay and score analysis in standard and mania.
- [Replay Anonymizer](https://github.com/srryabouthemess/ReplayAnonymizer) - Batch anonymizes stable and lazer OSR files including identifiers in lazer score information while preserving gameplay frames by default.
- [ReplayAnalyzer](https://github.com/cmyui/ReplayAnalyzer) - C# replay simulation with hit-result counts and slider tick/end statistics.
- [replayviewer-js](https://github.com/daladal/replayviewer-js) - TypeScript replay parser, re-judging engine and synchronized canvas renderer for all four rulesets.
- [Rewind](https://github.com/abstrakt8/rewind) - Interactive replay inspection with scrubbing, variable speed and hit-error visualization.
- [ScoreProcessor](https://github.com/ppy/osu/blob/master/osu.Game/Rulesets/Scoring/ScoreProcessor.cs) - Official score-state processor exposing judgement-driven score, accuracy and replay-reset state.
- [Ultimate osu! Analyzer](https://github.com/abraker95/ultimate_osu_analyzer) - Historical GUI and embedded analysis console for studying patterns, player performance and PP development. (Historical reference.)

## Pattern Recognition and Retrieval

- [BeatInsight](https://github.com/HaikonCF/BeatInsight) - Local beatmap analysis with pattern, section and skill-pressure classification. (Experimental.)
- [Mapperator](https://github.com/mappingtools/Mapperator) - Library for rhythm and spacing pattern retrieval and geometric reconstruction of playable beatmaps.
- [OSU STREAM DETECTOR](https://github.com/osufiles/OSU-STREAM-DETECTOR) - Local library search for stream maps using BPM constraints, also distributed as osustreams.
- [osu! Beatmap Atlas](https://osu-atlas.ameo.dev/) - Interactive visualization of map embeddings derived from player top-play co-occurrence.
- [osu!Pulse](https://pulse.layendan.dev/) - Map similarity and play-history recommendations using skill and difficulty features.
- [osu-beatmap-unpredictability](https://github.com/Setsukou727/osu-beatmap-unpredictability) - Experimental metric for beatmap pattern diversity and unpredictability. (Experimental.)
- [OsuMapMatcher](https://github.com/Ayreth/OsuMapMatcher) - Structural whole-map retrieval with weighted similarity, negative examples, divergence and constrained steering.
- [Tillerino](https://github.com/tillerino/tillerinobot) - IRC frontend and backend components for ppaddict recommendation services.

## Machine Learning and Foundation Models

- [BoBERT](https://github.com/token03/bobert) - Bidirectional beatmap representation model with local and global attention, crop contrast and a CPU-oriented distilled encoder.
- [BoBERT token encoder](https://github.com/token03/bobert/blob/master/core/model.py) - BobertEncoder.encode exposes packed contextual tokens and optional global-layer token outputs for downstream segment experiments.
- [CM3P](https://github.com/OliBomby/CM3P) - Contrastive beatmap and metadata encoders with optional audio conditioning for retrieval and downstream learning.
- [CM3P local embeddings](https://github.com/OliBomby/CM3P/blob/master/README.md) - Inference example exposes beatmap_embeds at approximately 16-second intervals for time-localized representation experiments.
- [osuBERT](https://github.com/khang06/osuBERT) - Pretrained masked beatmap encoder with a standard-map checkpoint described by its author.

## Generative Modeling

- [Beat Learning](https://github.com/sedthh/BeatLearning) - Research code and models for rhythm chart generation, including beatmap tokenization. (Historical reference.)
- [Beatmap-Patternizer](https://github.com/coremaze/Beatmap-Patternizer) - Reconstructs a beatmap using supplied local singletap/aim pattern files.
- [Mapperatorinator](https://github.com/OliBomby/Mapperatorinator) - Spectrogram-conditioned beatmap generation and automated modding framework supporting all modes.
- [osu!dreamer](https://github.com/jaswon/osu-dreamer) - Diffusion-based beatmap generation research implementation.
- [osu-diffusion](https://github.com/OliBomby/osu-diffusion) - Transformer-backed diffusion for generating standard hit-object coordinates from rhythm and spacing. (Historical reference.)
- [osumapper](https://github.com/kotritrona/osumapper) - TensorFlow-based automatic mapping with standard and mania examples. (Historical reference.)

## Player Modeling and Coaching

- [AimMod](https://github.com/veryCrunchy/aimmod) - Desktop coaching suite for replay analysis, practice task selection and retesting.
- [DeMotione osu! coach](https://github.com/DeMotione/osu-coach) - Replay-based skill measurement, goal-specific practice search and training plans.
- [osu! Stamina Trainer](https://github.com/ojcastaneda/osu-stamina-trainer) - Standard stamina-oriented map recommendation system with separate bot and server components.
- [osu!mania Skill Analyzer](https://github.com/Ruikosan/osu-mania-skill-analyzer) - Japanese and English replay analysis for per-finger errors, LN, jack and density skill profiles.
- [osu-local-profiles](https://github.com/jonathant09/osu-local-profiles) - Offline score history with filtering and PP recalculation for local gameplay analysis.
- [osu-replay-analysis](https://github.com/toroktomi/osu-replay-analysis) - Note-level replay simulation for player weakness estimation and unplayed-map accuracy prediction. (Experimental.)
- [Roxysu](https://github.com/Yon-Luc/Roxysu) - Local practice analytics with a query language, mastery metrics and dynamic collections.

## Practice Tools

- [cosu-trainer](https://github.com/hwsmm/cosutrainer) - Linux CLI and GUI for editing local beatmap speed and difficulty.
- [osu!trainer](https://github.com/FunOrange/osu-trainer) - Rapid difficulty and speed adjustments for making local training beatmaps.
- [osu-AutoBeatmapConstructor](https://github.com/firedigger/osu-AutoBeatmapConstructor) - Configurable pattern-training beatmap generator that remaps selected sections of a base map.
- [Strain (jonathah)](https://osu.ppy.sh/community/forums/topics/2236045?start=unread) - Standalone Windows tapping practice application measuring key rate, consistency, alternation and key balance.

## Motor Learning and Experimental Methods

- [osu! aim tool](https://github.com/abraker-osu/osu_aim_tool) - Parameterized aim experiments with hit variance plotted against BPM and note distance. (Experimental.)
- [osu! coach Star-Scale IRT](https://github.com/DeMotione/osu-coach/blob/main/docs/star-scale-irt.md) - Experimental skill measurement engine using item-response-theory-inspired rating and difficulty calibration. (Experimental.)
- [osu! Performance Analyzer](https://github.com/abraker-osu/osu-play-analyzer) - Multi-replay pattern and motion analysis with HDF5 session storage and experimental task generation. (Experimental.)

## Mapping and Editing

- [AxerBot](https://github.com/hiviexd/axerbot) - Discord bot with mapping and modding features.
- [Bezier Approximation](https://github.com/OliBomby/Bezier-Approximation) - Approximates arbitrary slider paths with a Bezier curve.
- [Image to Anchors](https://github.com/olibomby/image-to-anchors) - Transforms raster images or image sequences into slider anchor text for the osu! editor.
- [LegacyEditorBeatmapPatcher](https://github.com/ppy/osu/blob/master/osu.Game/Screens/Edit/LegacyEditorBeatmapPatcher.cs) - Official patcher applying differences between serialized legacy beatmap states to editor state.
- [Mapping Tools](https://github.com/OliBomby/Mapping_Tools) - Collection of beatmap editing, geometry, timing and hitsound transformation utilities.
- [Mapset Verifier](https://github.com/Naxesss/MapsetVerifier) - Extensible beatmap QA application for quantifiable ranking and structural issues.
- [osu! Studio](https://github.com/sk1pti/osu_studio) - Offline-oriented Windows mapping toolkit for file structure validation, map editing and rate/fragment transformations.
- [osu-collaboration-bot](https://github.com/mappingtools/osu-collaboration-bot) - Discord mapping collaboration bot that assigns beatmap sections and merges submitted parts.
- [osu-map-analyzer (Novereem)](https://github.com/Novereem/osu-map-analyzer) - Browser-side comparison of beatmap revisions, strain timelines and mapping statistics.
- [osucad](https://osucad.com/) - Collaborative browser beatmap editor.
- [sobe](https://github.com/sorangan1/sobe) - Standalone osu.Framework beatmap editor with direct read and write of the lazer Realm library.
- [Taiko Editor (Alchyr)](https://osu.ppy.sh/community/forums/topics/1373230) - External taiko editor with multi-difficulty editing, collaborative mapping and function-based SV generation.

## Timing and Audio

- [BPM Timing Analyzer](https://github.com/tt-saku/bpm-timing-analyzer) - NumPy-based audio tempo estimation with support for BPM variation and osu TimingPoints output.
- [osu-autotiming](https://github.com/Dekovner/osu-autotiming) - Audio-to-timing-point estimator handling tempo changes, offsets and metrical structure.
- [Tempora](https://github.com/teamkongehund/Tempora) - GUI for aligning recordings with a variable-tempo metronome by editing timing points.

## Skinning and Rendering

- [osu-preview](https://github.com/jerryzhu99/osu-preview) - Firefox and Chrome extension for beatmap gameplay previews.
- [osu-preview-renderer](https://github.com/ZHAO20060708/osu-preview-renderer) - Containerized headless beatmap preview rendering with a pinned patched lazer build and H264 AAC video output.
- [osuSkinChecker](https://github.com/RoanH/osuSkinChecker) - Skin asset inventory, SD/HD image checks and animation-frame detection.
- [OsuSkinMixer](https://github.com/rednir/OsuSkinMixer) - Mixes individual skin elements and sounds through a graphical editor.
- [storybrew](https://github.com/Damnae/storybrew) - Scriptable storyboard editor with rapid preview of code and sprite changes.

## Input Devices and Drivers

- [O3C Tapscope](https://github.com/trytodupe/o3c-tapscope) - Records SayoDevice O3C Hall-sensor depth and host key events on a common clock and aligns the capture with osu! replays.
- [OpenTabletDriver](https://github.com/OpenTabletDriver/OpenTabletDriver) - Cross-platform user-mode tablet driver and configuration architecture for input-device research.

## Latency and Performance

- [OSLTT](https://github.com/OSRTT/OSLTT) - Open latency measurement project with desktop software, firmware and circuit diagram.
- [osu-winello](https://github.com/nellokudo/osu-winello) - Linux installer for osu!stable using patched wine-osu with optimization documentation.
- [osu.Framework FramedClock](https://github.com/ppy/osu-framework/blob/master/osu.Framework/Timing/FramedClock.cs) - Frame-sampled clock abstraction for interpreting timing observations and deterministic test scheduling.
- [osutop](https://github.com/grish11/osutop) - Linux TUI for inspecting audio, OS and lazer latency-related settings.
- [Perfetto Clock Sync](https://perfetto.dev/docs/concepts/clock-sync) - Multi-clock trace synchronization documentation for cross-layer latency experiments.
- [PresentMon](https://github.com/GameTechDev/PresentMon) - Windows graphics performance instrumentation for CPU, GPU and display-frame timing.
- [Rhythm Latency Tester](https://github.com/RULZOUR/rhythm-latency-tester) - Tap-to-beat test estimating a behavioral timing offset.

## Testing and Verification

- [Mapset Verifier custom checks](https://github.com/Naxesss/MapsetVerifier/blob/main/docs/CUSTOM_CHECKS.md) - Documented DLL extension interface for adding domain-specific beatmap validation rules.
- [osu-rs lazer-oracle](https://github.com/nevihub/osu-rs/blob/main/tools/lazer-oracle/README.md) - Pinned official assemblies execute headless ReplayPlayer, prepared objects, hitsounds and per-judgement score/health traces; fixture and golden generation. (Experimental.)
- [osu-rs PORT-CHECKLIST](https://github.com/nevihub/osu-rs/blob/main/docs/PORT-CHECKLIST.md) - Port coverage checklist reports 212 of 264 in-scope rows PROVEN under its own golden-test definition. (Experimental.)
- [Tapweave implementation status](https://github.com/Martin-Karsten/tapweave/blob/main/docs/status.md) - Implementation status tracks scoped upstream compatibility gates and explicit remaining acceptance gaps. (Experimental.)
- [Tapweave Reference Host](https://github.com/Martin-Karsten/tapweave/blob/main/engine/reference-host/README.md) - Pinned upstream source host for decoder, prepared geometry, controlled frame schedules, gameplay and semantic differential testing. (Experimental.)
- [TestSceneLegacyHitPolicy](https://github.com/ppy/osu/blob/master/osu.Game.Rulesets.Osu.Tests/TestSceneLegacyHitPolicy.cs) - Upstream replay-fixture tests for legacy hit policy and notelock behavior.

## Storage and Library Management

- [BeatmapExporter](https://github.com/kabiiQ/BeatmapExporter) - Filtered bulk export from lazer hashed storage and Realm into OSZ archives and other documented resource formats.
- [CollectionDowngrader](https://github.com/PinNaCode/CollectionDowngrader) - Converts lazer Realm collection data to stable collection.db.
- [CollectionManager](https://github.com/Piotrekol/CollectionManager) - Creates, edits and exports beatmap collections for library-management workflows.
- [Collections Studio](https://github.com/TheAussie/collections-studio) - Desktop collection editor for stable collection.db and lazer client.realm with migration and verified backup support.
- [lazerfuse](https://github.com/clack120/lazerfuse) - Linux FUSE view of lazer hashed content and Realm metadata as stable-style Songs, Skins and Replays folders.
- [osu!Collector](https://osucollector.com/) - Community-authored beatmap collections for map discovery and collection research.
- [osu!lazer to stable](https://github.com/MedeiaBeliar/osu-lazer-to-stable) - Mirrors selected lazer mania beatmaps to stable Songs using copied charts and NTFS hard links for shared assets.
- [osu-db](https://docs.rs/osu-db/latest/osu_db/) - Rust parser and serializer for stable binary databases, collections, scores and replays.
- [osu-local-profiles attempt recovery](https://github.com/jonathant09/osu-local-profiles/blob/main/CHANGELOG.md) - Session-log ingestion recovers the existence of incomplete attempts not represented by saved replay files.
- [TcNo osu Cleaner](https://github.com/tcnoco/tcno-osu-cleaner) - C# tool to remove or move selected unused beatmap assets.

## Datasets and Research Artifacts

- [osu2017](https://github.com/instr3/osu-dataset) - Frozen beat, chord and key annotation benchmark covering 142 tracks.
- [Osu2MIR / osu2beat2025](https://github.com/ziyunliu4444/osu2mir) - Beat and downbeat annotation extraction pipeline and curated subset for music-information-retrieval research.

## Networking and Multiplayer

- [bancho.js](https://github.com/ThePooN/bancho.js) - Bancho IRC library for chat and authorized multiplayer lobby administration.
- [BanchoMultiplayerBot](https://github.com/matte-ek/banchomultiplayerbot) - C# host rotation bot built on BanchoSharp, osu.NET and rosu-pp.
- [BanchoSharp](https://github.com/hburn7/BanchoSharp) - C# Bancho IRC client with events and multiplayer administration support.
- [osu-ahr](https://github.com/meowhal/osu-ahr) - Multiplayer host rotation implemented as a player queue with voting.
- [osu-server-spectator](https://github.com/ppy/osu-server-spectator) - Official server implementation for transporting spectator data between clients.

## Tournament Tools

- [bracket.json generator](https://github.com/rrailgun/bracket.json-generator) - Generates and updates the lazer tournament client's bracket configuration.
- [Brigitta](https://github.com/hburn7/brigitta) - IRC client designed for osu! tournament referees with documented .NET 9 runtime. (Historical reference.)
- [Community Tournament Tracker](https://github.com/Hiviexd/tournament-tracker) - Tournament correspondence service with a documented API and mappool compliance workflow.
- [Lazer qualifier bracket generator](https://github.com/DRCallaghan/osu-lazer-qualifier-results-bracket-generator) - Generates bracket.json for the lazer tournament client from qualifier results.
- [Mappool Compliance Checker](https://github.com/hburn7/mappool-compliance-checker) - Checks proposed tournament map pools against official content-usage conditions.
- [Tosurnament](https://github.com/spartanplume/tosurnament) - Discord bot for tournament spreadsheet coordination.

## Streaming and Video Production

- [danser-go](https://github.com/Wieku/danser-go) - GUI and CLI visualizer that can render standard replays to video.
- [JKPS](https://github.com/tonetfal/jkps) - Configurable keyboard and mouse state, key-rate and BPM display for rhythm games.
- [mania2mp4](https://github.com/Flezzonkeys/mania2mp4) - Linux mania replay video rendering with stable ScoreV1 rejudgement and recorded-count comparison.
- [Miru Renderer](https://osu.ppy.sh/community/forums/topics/2202714) - Web osu!mania replay video renderer with skin and HUD customization and optional desktop uploader.
- [omrdr](https://github.com/hepbep/omrdr) - Local mania replay-to-video application with configurable scroll speed and judgement overlays.
- [osr2mp4](https://github.com/uyitroa/osr2mp4-app) - GUI wrapper for osr2mp4-core replay video conversion. (Historical reference.)
- [osr2mp4-core](https://github.com/uyitroa/osr2mp4-core) - Underlying replay video converter linked by osr2mp4-app, with Cython curve and FFmpeg writer extensions. (Historical reference.)
- [osu-mania-replay-renderer (Nico69)](https://github.com/Nico69Lmao/osu-mania-replay-renderer) - GPU-first local mania replay rendering with OpenGL and hardware video encoding when available. (Experimental.)
- [StreamCompanion](https://github.com/Piotrekol/StreamCompanion) - Broadcast overlay infrastructure for score, map metadata and key counters.
- [tosu](https://github.com/tosuapp/tosu) - Local broadcast telemetry and overlay compatibility for stable, lazer and tourney clients.

## Developer Libraries and SDKs

- [@haruhimemoe/osu](https://github.com/haruhimemoe/osu) - TypeScript schemas, API client, replay header decoder and tournament bracket helpers.
- [aiosu](https://pypi.org/project/aiosu/) - Asynchronous Python client for osu! API v1 and v2.
- [Bathbot](https://github.com/MaxOhn/Bathbot) - Open bot implementation with score queries, tracking and comparison workflows.
- [Mapping Tools Core](https://github.com/OliBomby/Mapping_Tools_Core) - Reusable C# core behind Mapping Tools, published as MappingTools.Core.
- [ossapi](https://pypi.org/project/ossapi/) - Python API wrapper with synchronous and asynchronous API v2 clients and legacy API support.
- [osu-api-extended](https://github.com/cyperdark/osu-api-extended) - TypeScript wrapper covering osu! API v1 and v2 endpoints.
- [osu-classes](https://github.com/kionell/osu-classes) - Shared TypeScript class structure, interfaces and utilities for game-related libraries.
- [osu.NET](https://github.com/minisbett/osu.NET) - C# osu! API v2 wrapper supporting public-scope endpoints and .NET hosting integration.
- [osu.py (Sheepposu)](https://pypi.org/project/osu.py/) - Python osu! API v2 wrapper providing sync/async clients, token refresh and rate-limit handling.
- [OsuSharp](https://github.com/kiritsu/osusharp) - C# API wrapper distributed via NuGet with .NET 6 support documented.
- [ppy.osu.Game (NuGet)](https://www.nuget.org/packages/ppy.osu.Game/) - Official packaged game assembly for building reference hosts and compatible research tooling.
- [rosu-v2](https://github.com/MaxOhn/rosu-v2) - Rust client for osu! API v2 with typed access to online metadata.
- [vibrio](https://github.com/notjagan/vibrio) - Exposes an API for internal osu!lazer functionality including performance point calculation.
- [vibrio-python](https://github.com/notjagan/vibrio-python) - Python bindings to vibrio for access to lazer functionality.

## Papers and Research

- [GOCT (ISMIR 2023)](https://github.com/stet-stet/goct_ismir2023) - Code accompanying beat-aligned spectrogram-to-sequence chart generation research.
- [Investigating Osu! (2026)](https://hdl.handle.net/10012/23782) - University thesis reporting interviews with community members about spatiotemporal input demands, devices and strategies.
- [MIREX 2026 Rhythm Game Chart Generation](https://music-ir.org/mirex/wiki/2026%3ARhythm_Game_Chart_Generation) - Task bibliography and research entry point for comparing rhythm-game chart generators.
- [Osu2MIR (2025)](https://arxiv.org/abs/2509.12667) - Paper on extracting beat and downbeat annotations from community-authored osu! charts.
- [Procedural Content Generation of Rhythm Games Using Deep Learning Methods (2019)](https://hdl.handle.net/10119/18205) - Research on fuzzy labels and C-BLSTM for music-to-four-key rhythm-game content generation.
- [Tachyon (2020)](https://doi.org/10.1109/CENIM51130.2020.9297913) - Research prototype using osu.Framework and BASS for automatic rhythm-game beatmap generation.

## Related Lists

- [cl8n/awesome-osu](https://github.com/cl8n/awesome-osu) - Historical general-purpose list.
- [CirclePeople/osu-list](https://github.com/CirclePeople/osu-list) - Community projects and developer libraries.
- [osu! Game Resources](https://resources.osucord.moe/) - Community-facing tools and guides.
- [Osuck Tools](https://tools.osuck.net/) - General tool discovery directory.
- [Awesome osu! tournaments](https://awesome-osu.subject.moe/) - Tournament-specific resources.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Edit the relevant source record in `registry/resources/` and referenced evidence, not this generated list.

Original index annotations and maintenance code: [CC0 1.0](LICENSE). Third-party software, data, model weights, game assets and source documents retain their own terms. This is an unofficial research index and is not affiliated with ppy Pty Ltd.
