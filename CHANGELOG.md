# Changelog

## 0.1.23 - 2026-12-09
- Fix options editing on current Home Assistant and correctly update existing entries through Reconfigure.
- Persist expiry overrides independently of replacement dates; clear them when an item is marked replaced.
- Expand the built-in item types and accept custom types in setup and editing.
- Add every-N-days, monthly day-of-month, and monthly ordinal-weekday schedules.
- Keep overdue monthly items expired until replacement and handle shorter months and leap years.

## 0.1.22 - 2026-02-18
- Added the ability to modify the entity duration
- Added logging

## 0.1.21 - 2025-08-29
- Added update_expiry service, set idle staticlly on restart

## 0.1.20 - 2025-08-29
- Maybe this time it will work??

## 0.1.19 - 2025-08-29
- Fix button idle state and partial option updates

## 0.1.18 - 2025-08-29
- Allow reconfiguring consumables from the UI including name, type, duration and expiry date override
- Fix expiry date override parsing when provided as a string
- Ensure replace button state returns to idle after Home Assistant restart

## 0.1.17 - 2025-08-29
- Bug fix for 0.1.16

## 0.1.16 - 2025-08-29
- Allow editing consumables without re-entering unchanged fields

## 0.1.15 - 2025-08-29
- Set default state of replace button to idle, set override expiry date to respect override start date + days

## 0.1.14 - 2025-08-28
- Remove mandatory fields restriction in editing

## 0.1.13 - 2025-08-28
- Allow reconfiguring consumables from the UI

## 0.1.12 - 2025-08-26
- Bug fixes for Expiration Override

## 0.1.11 - 2025-08-26
- Allow reconfiguring consumables from the UI including name, type, duration and expiry date override

## 0.1.10 - 2025-08-26
- Link sensor and button to a renamable device

## 0.1.8 - 2025-08-26
- 10th Tries a charm?

## 0.1.8 - 2025-08-26
- Revert to original config flow

## 0.1.7 - 2025-08-26
- More Blank Config Fixes

## 0.1.6 - 2025-08-26
- Blank Config Fixes

## 0.1.5 - 2025-08-26
- Workflow Fixes

## 0.1.4 - 2025-08-26
- Config Flow GUI Fix

## 0.1.3 - 2025-08-26
- Setup deps to ensure this works via HACS

## 0.1.2 - 2025-08-26
- Prepare package metadata for release.

## 0.1.1 - 2025-08-26
- Add Home Assistant manifest.
- Set code owner to @dfiore1230.
- Add minimal smoke test to satisfy CI.

## 0.1.0 - 2025-08-26
- Initial release.
