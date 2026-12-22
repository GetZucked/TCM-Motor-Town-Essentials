# TCM — Official Development Roadmap

**Tommy's Custom Menu · Motor Town: Behind the Wheel**

**Less Grinding. More Playing.**  
**Your Game. Your Rules.**

Last updated: December 22, 2026

This roadmap sets out the planned release order for TCM. Our focus is reliable gameplay customization, a polished interface, ease of installation, and meaningful quality-of-life improvements. TCM remains free, with no paywalls or subscriptions.

## Release overview

| Version | Release | Status |
| --- | --- | --- |
| v2.0.0 | First public release — 68 gameplay and management capabilities | Previous release |
| v2.0.1 | Instant Construction Hotfix | Previous release |
| v2.0.2 | Community Quality of Life Update — customization and five interface languages | Released December 19, 2026 — previous release |
| v2.1.0 | The Essentials Expansion — 83 gameplay and management capabilities | Released December 21, 2026 — previous release |
| v2.1.1 | Vehicle Tuning Stability Hotfix — same 83 capabilities | Previous public release |
| v2.5.0 | Compatibility & Controls Update — 84 capabilities | Current public release — December 22, 2026 |
| v2.5.1 | To be determined | Future milestone; scope not approved |
| v2.6.0 | To be determined | Future milestone; scope not approved |

## v2.0.0 — First public release

**Status: Previous public release; superseded by v2.0.1.**

**68 distinct gameplay and management capabilities · 9 main tabs · 28 secondary navigation panels**

The first public version of TCM introduced a unified suite of gameplay customization, vehicle tuning, hauling, company management and quality-of-life tools.

### Public release feature inventory

| Category | Count | Included capabilities |
| --- | ---: | --- |
| Player | 8 | Player Payouts (1–100×); Movement Speed; Player Gravity; Character Size; Ragdoll; Launch; Waypoint Teleportation; Return to Previous Location |
| Property | 3 | Property Statistics; Free Properties; Instant Construction |
| Vehicle | 19 | Fill Fuel / Battery; Unlimited Fuel; Unlimited Battery; Vehicle Protection; Repair Vehicle; Recover Vehicle; Flip Vehicle; Dirt Level / Clean Vehicle; Engine Power; RPM Limit; Engine Response; Turbo Torque; Tire Grip; Steering Angle; Brake Strength; Spring Stiffness; Spring Length; Compression Damping; Vehicle Size |
| Hauling | 6 | Landing Gear Control; Delivery Teleportation; Big Haul; Trailer Braking; Trailer Spring Stiffness; Trailer Compression Damping |
| Towing | 7 | Big Pull (winch force); Maximum Cable Length; Hydraulics Without Throttle; Hydraulic Strength; Hydraulic Speed; Remote Winch Retraction / Extension; Cut Selected Cables |
| Company | 6 | Automatic Fleet Repair; Unlimited Fleet Fuel; Clean Company Fleet; Fleet Statistics; Recorded Fleet Financial History; Company Payouts (1–100×) |
| World | 5 | Time of Day and Presets; Freeze Time; Time Speed; Weather Presets; Traffic Density |
| Troll / Player Targeting | 14 | Player Information; Spectate Player; Network Diagnostics; Prop Transformation; Invisible Player; Big Head Mode; Clone Army; Human Beyblade; Moonwalk (experimental); Forced Dance; Vehicle Beyblade; Car Hydraulics; Slidey Mode; World Gravity |
| **Total** | **68** | |

Additional interface and distribution conveniences include F4 menu access, automatic session detection, optional status bar, menu control reset, and an automated installer with bundled UE4SS.

**Counting method:** Reviewed the public R37.32 release interface. Each distinct gameplay adjustment, action or management capability is counted once; paired operations (such as winch retraction/extension and dirt adjustment/cleaning), repeated controls, presets, Apply/Restore buttons, interface settings and installer functionality are not counted separately. Experimental public controls are included and marked where applicable. This is a feature inventory, not an assertion of universal multiplayer compatibility or an independent runtime test of every control. Features depend on game version, session authority and permissions; Instant Construction is limited to single-player and player-hosted sessions, and world time, weather and traffic controls are intended for single-player.

## v2.0.1 — Instant Construction Hotfix

**Status: Previous public version (December 17, 2026).**

- Resolved the reported native compatibility issue affecting Instant Construction on Motor Town v0.7.20 Stable.
- Player-hosted construction and save persistence verified by the developer.
- Existing safety checks and all 68 features retained.
- This targeted hotfix remains part of the stable v0.7.20 baseline.

[View release](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.0.1)

## v2.0.2 — Community Quality of Life Update

**Status: Released — previous public version; developer tested on Motor Town v0.7.20 Stable.**

**Public release: Saturday, December 19, 2026.**

[View v2.0.2 release](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.0.2).

With no confirmed release date for Motor Town v0.7.21, we don't want players on the current stable game to wait for requested interface improvements. Community feedback has made customization and language support a priority, so these quality-of-life changes were brought forward to TCM v2.0.2 for Motor Town v0.7.20 Stable.

This targeted interim update focused on accessibility, personalization and community support. All 68 existing gameplay and management capabilities and the v2.0.1 Instant Construction hotfix were retained. The interface settings carry forward into v2.1.0.

### Language support

- English
- Brazilian Portuguese — Português (Brasil)
- German — Deutsch
- Spanish — Español
- French — Français

Switch languages instantly under **Settings → Menu Settings → Language**. Language preferences are saved locally. Brazilian Portuguese has been reviewed by a native speaker; the developer has reviewed the multilingual build in-game. Some technical messages, game-specific names and legal wording remain in English.

**THEO — Sound Design & Brazilian Portuguese Localization Reviewer**

### Expanded menu settings

v2.0.2 provides additional ways to personalize the interface. These settings are separate from the 68 gameplay and management capabilities.

**Appearance & Display**

- **Feature Illustrations:** Show or hide feature artwork without removing gameplay controls.
- **Window Opacity:** Adjust the menu from 30% to 100% opacity on supported systems.
- **Startup Animation:** Enable or disable the automatic intro and replay it on demand.
- **Show Status Bar:** Keep or hide the existing in-game status display.

**Navigation & Controls**

- **Custom Menu Toggle Key:** Choose an alternate shortcut; F4 always remains available.
- **Remember Last Selected Tab:** Reopen on your last tab at the next game launch.
- **Default Menu Tab:** Choose the starting tab when remembering the last tab is disabled.

**Window & Layout**

- **Remember Window Size & Position:** Save your preferred menu placement across sessions.
- **Layout Presets:** Switch between Compact, Standard and Expanded.
- **Center Window:** Quickly return the menu to the center of the screen.
- **Reset Menu Preferences:** Restore default interface preferences without changing gameplay or saved game data.

**Local Preferences & Support**

- **Automatic Preference Saving:** Menu preferences are stored locally and automatically.
- **Copy Build Information:** Copy the TCM version, developer and framework for support.

**Community & Updates**

- **Official Discord:** In-menu shortcut to the community and support.
- **Check for Updates:** Manual public release check without searching announcements; no automatic installation.

[View the v2.0.2 settings on the visual roadmap](https://getzucked.github.io/TCM-Motor-Town-Essentials/roadmap.html#v202).

## v2.1.0 — The Essentials Expansion

**Status: Released December 21, 2026, for Motor Town v0.7.20 Stable; superseded by the v2.1.1 hotfix.**

**83 gameplay and management capabilities (+15) · 10 main tabs · 33 secondary navigation panels · 12 built-in themes plus Custom Theme · five interface languages**

| Category | Gameplay and management capabilities |
| --- | ---: |
| Player | 12 |
| Property | 3 |
| Vehicle | 19 |
| Hauling | 5 |
| Towing | 15 |
| Job Teleportation | 4 |
| Company | 6 |
| World | 5 |
| Troll / Player Targeting | 14 |
| **Total** | **83** |

### Shipped in this release

- Complete theme system: 12 presets, custom theme colors, live previews, matching banners and theme-aware icons; persistent preferences.
- Advanced in-cab recovery: an independent movable and resizable towing panel, vehicle equipment discovery, categorized controls, independently mapped stabilizers, boom extension and elevation, rotation, hook positioning, tow attachment/detachment, PTO throttle, and compatible bed/ramp operation.
- Expanded occupied-vehicle waypoint teleportation; dedicated Cargo, Rescue, Towing and Taxi navigation. Cargo Delivery Teleportation is counted once despite retaining its existing Hauling shortcut.
- Global and per-category XP multipliers (1–10×), manual positive XP addition, reset of future earning rates, and acknowledgment that earned XP is permanent.
- Collapsible settings, refined navigation and icons, waypoint-transition and tow-drop-off fixes, corrected manual XP awards, reduced unnecessary background diagnostics and telemetry.

The feature count uses the same capability-based method as v2.0.0. It does not count individual buttons, opposite motion directions, theme choices, presets, repeated equipment instances or interface settings. It is a source inventory, not a guarantee of every vehicle or session being compatible. Bed/ramp support depends on mapped native equipment and has not been validated on every carrier. Job and occupied-vehicle waypoint relocation currently retain Standalone/Host and native authority checks. XP changes are permanent.

[Explore the v2.1.0 showcase](https://getzucked.github.io/TCM-Motor-Town-Essentials/#community-update) · [View v2.1.0 release](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.1.0).

Already released customization, navigation and progression work has been removed from the future milestone deliverables. No replacement features have been added.

## v2.1.1 — Vehicle Tuning Stability Hotfix

**Status: Previous public release; superseded by v2.5.0.**

- Corrected applied vehicle tuning reverting after heavy impacts, including Big Haul and attached-trailer tuning.
- Corrected unreadable Apply Theme and Revert Preview buttons in the Minimalist theme.
- Vehicle tune retention confirmed on the official dedicated server.
- No new gameplay capabilities or changes to the approved roadmap.

[View the v2.1.1 hotfix](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.1.1).

## v2.5.0 — Compatibility & Controls Update

**Status: Current public release — December 22, 2026 · Motor Town 0.7.21.**

**84 distinct gameplay and management capabilities · 23 supported keybind actions · 12 built-in themes plus Custom Theme · 5 interface languages**

- Restored Instant Construction compatibility, corrected property valuation and restored Sunny, Rain, Fog and Restore Weather Defaults in supported authority sessions.
- Added Unlimited Stamina with normal drain restored when disabled.
- Player movement speed, gravity and character size sliders can be adjusted while enabled.
- Added a local Keybind Manager for 23 supported actions, including function keys and modifier combinations. Duplicate/reserved shortcuts are checked; bindings are saved locally.
- Replaced manual XP amount entry with Add 1 Level. Changes are permanent; native level readback verifies the result.
- Improved in-cab hydraulic motion, independent idle assistance, discovery of supported boom, crane, hook and stabilizer components, and native PTO throttle readback.
- Retained the v2.1.1 vehicle/hauling collision tune retention and Minimalist theme contrast fixes, existing themes, job teleportation and menu settings.

The new feature total is calculated consistently with the prior inventory: 83 existing gameplay and management capabilities plus Unlimited Stamina. The revised XP award is an existing capability, and sliders, shortcut settings, expanded equipment coverage and bug fixes are not counted as new individual gameplay capabilities.

The release was reprioritized from additional visual development to compatibility and requested gameplay controls based on community feedback. The original illustration and animation expansion is no longer a committed milestone. Earlier visual previews remain development history and already released themes and interface features remain supported.

[View v2.5.0 release](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.5.0) · [Latest release showcase](https://getzucked.github.io/TCM-Motor-Town-Essentials/#community-update).

## v2.5.1 — To Be Determined

**Status: Future milestone; no feature scope or release date approved.**

TCM v2.5.0 delivers the prioritized stamina, manual progression and control improvements. Further development begins with a fresh roadmap, informed by player feedback, native feasibility, compatibility and validation. Any future scope will be approved before it is advertised.

## v2.6.0 — To Be Determined

**Status: Future milestone; feature scope awaiting approval.** No additional features or dates are committed.

## Roadmap and release policy

- Approved releases have a fixed feature scope and release order. v2.0.2 and v2.1.0 delivered approved work ahead of the original roadmap. Already released features are not repeated as future deliverables; v2.5.1 begins with a fresh, uncommitted scope. New gameplay suggestions are evaluated for future releases.
- A locked feature scope does not freeze development: compatibility, performance, stability, installer maintenance, security and critical bug fixes may continue as the game evolves. Any impact on the roadmap will be explained publicly.
- Features are not advertised as available until released. Planned features remain subject to technical feasibility and successful testing; any necessary scope change will be documented rather than silently removed or substituted.
- v2.0.2 was released December 19, v2.1.0 on December 21 and v2.5.0 on December 22, 2026. No future release date is committed.
- Multiplayer support is feature-dependent and intended only for authorized sessions where permitted. Session limitations will be documented.
- Future versions will be added to this roadmap only after their scope is approved. Community suggestions are welcome but are not automatic release commitments.

## Official resources

- [Visual development roadmap](https://getzucked.github.io/TCM-Motor-Town-Essentials/roadmap.html)
- [Official website](https://getzucked.github.io/TCM-Motor-Town-Essentials/)
- [Public releases](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases)
- [User manual](https://getzucked.github.io/TCM-Motor-Town-Essentials/manual.html)
- [Official Discord](https://discord.gg/MJJ9Yveduk)

TCM is an independent community modification and is not affiliated with or endorsed by the game developer.
