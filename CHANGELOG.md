
# Changelog

## [0.2.1] - 2026-12-07
### Fixed
- Fix the emergance of set copy warnings in Calcualtion manager

## [0.2.0] - 2026-12-03
### Added
- Introduced a validation procedure for the RAS system to assess deviations between values before and after the RAS adjustment.
- Added automatic generation of a validation file in the log directory.
### Changed
- Reworked the logging configuration by introducing a dedicated logger for the TiMBA Trade package.
- Separated Trade module logging from the root logger to prevent duplicate log messages and avoid interference with the main TiMBA logging configuration.

## [0.1.6] - 2026-10-21
### Fixed
- Reworked path resolution by introducing a centralized path dictionary. This enables dynamic path definitions in downstream projects and resolves common file-not-found errors.

## [0.1.5] - 2026-10-21
### Added
- Support for specifying a custom BACI data filename.
### Changed
- Reorganized output paths for bilateral trade results.
- Updated log filenames to identify bilateral trade logs.
- Improved input and output path handling.
### Fixed
- Ensured logging resources are properly closed after processing.
- Suppressed pandas `SettingWithCopyWarning` during execution.

## [0.1.4] - 2026-10-20
### Fixed
-Adapt TiMBA main model package dependencies to allow compatablity between main module and the submodule TiMBA_Trade

## [0.1.3] - 2026-10-20
### Fixed
- Included configuration files in the published Python package.

## [0.1.2] - 2026-10-20
### Fixed
- Fixed inconsistent handling of input data directories across entry
  points, improving usability of the PyPI distribution.
### Documentation
- Updated the README to document the revised folder path handling.

## [v0.1.1] - 2026-10-19
### Added
- Added a command-line interface (CLI) as an alternative entry point for running the trade module.
- Added the `trade_module run` command for executing the module after installation.
### Documentation
- Updated the README for the CLI entry point and its usage.
