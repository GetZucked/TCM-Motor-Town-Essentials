# TCM — Official Development Roadmap

**Tommy's Custom Menu · Motor Town: Behind the Wheel**

**Less Grinding. More Playing.**  
**Your Game. Your Rules.**

Last updated: December 18, 2026

This roadmap sets out the planned release order for TCM. Our focus is reliable gameplay customization, a polished interface, ease of installation, and meaningful quality-of-life improvements. TCM remains free, with no paywalls or subscriptions.

## Release overview

| Version | Release | Status |
| --- | --- | --- |
| v2.0.0 | First public release — 68 gameplay and management capabilities | Previous release |
| v2.0.1 | Instant Construction Hotfix | Released — current public version |
| v2.0.2 | Community Quality of Life Update — customization and five interface languages | Planned December 19, 2026 at 4:00 PM CST; release candidate tested on v0.7.20 Stable |
| v2.5.0 | Full Visual Convergence | Ongoing development — feature scope locked; compatibility, performance and installer validation |
| v2.5.1 | Player Progression Update — 3 planned gameplay features | Scope locked; development begins after v2.5.0 release |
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

**Status: Released — current public version (December 17, 2026).**

- Resolved the reported native compatibility issue affecting Instant Construction on Motor Town v0.7.20 Stable.
- Player-hosted construction and save persistence verified by the developer.
- Existing safety checks and all 68 features retained.
- This targeted hotfix remains part of the stable v0.7.20 baseline.

[View release](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases/tag/v2.0.1)

## v2.0.2 — Community Quality of Life Update

**Status: Release candidate — tested by the developer on Motor Town v0.7.20 Stable; not yet publicly released.**

**Planned public release: Saturday, December 19, 2026 at 4:00 PM CST (22:00 UTC).**

With no confirmed release date for Motor Town v0.7.21, we don't want players on the current stable game to wait for requested interface improvements. Community feedback has made customization and language support a priority, so these quality-of-life changes are being brought forward to TCM v2.0.2 for Motor Town v0.7.20 Stable.

This is a targeted interim update focused on accessibility, personalization and community support. All 68 existing gameplay and management capabilities and the v2.0.1 Instant Construction hotfix are retained. TCM v2.0.1 remains the current public release until v2.0.2 is published.

### Language support

- English
- Brazilian Portuguese — Português (Brasil)
- German — Deutsch
- Spanish — Español
- French — Français

Switch languages instantly under **Settings → Menu Settings → Language**. Language preferences are saved locally. Brazilian Portuguese has been reviewed by a native speaker; the developer has reviewed the multilingual build in-game. Some technical messages, game-specific names and legal wording remain in English.

**THEO — Sound Design & Brazilian Portuguese Localization Reviewer**

### Expanded menu settings

The v2.0.2 release candidate provides additional ways to personalize the interface. These settings are separate from the 68 gameplay and management capabilities.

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

## v2.5.0 — Full Visual Convergence

**Status: Ongoing development — feature scope locked; compatibility, performance and installer validation in progress.**

**Release scope**

- Compatibility updates for Motor Town 0.7.21, with final validation against the stable game build.
- Redesigned interface with 30 dedicated feature illustrations and improved feature-specific visualizations.
- Refined navigation, carrying forward v2.0.2 interface customization, persistent preferences and five interface languages.
- Restored weather presets and improved time-of-day controls.
- Context-sensitive vehicle controls and quality-of-life refinements.
- Carry forward integrated official Discord access and manual Update Center.
- Automated installer and in-place upgrade experience.

[View the v2.5.0 development screenshots on the visual roadmap](https://getzucked.github.io/TCM-Motor-Town-Essentials/roadmap.html#v25-menu-settings). These show the planned v2.5.0 interface, not the v2.0.2 interface. The v2.0.2 menu settings and translations will carry forward.

### Compatibility and release validation

Testing on the evolving Motor Town 0.7.21 public-test branch has identified compatibility changes that require continued development of the installer and its bundled components. Appearance controls, Sunny, Rain, Fog, time controls and Instant Construction have been restored or validated in development testing. Background polling and menu performance have also been optimized; performance is still being evaluated, particularly in dense traffic and adverse weather.

The installer will continue to be maintained and tested against relevant game build changes. Final compatibility, regression, upgrade and performance validation will take place on the stable Motor Town build before the public release. No additional features or fixed v2.5.0 release date are committed. TCM v2.0.1 remains the current public release until v2.0.2 is published.

## v2.5.1 — Player Progression Update

**Status: Planned; development has not started.**

**Release scope**

- Adjustable Player XP Multiplier.
- Unlimited Stamina toggle.
- Vehicle Level Requirement Override.

Development will begin after v2.5.0 is released, using the stable Motor Town build. All three features will be investigated and tested before publication. Controls are intended to be optional and disabled by default, with normal gameplay preserved when disabled. Supported session types and limitations will be documented after testing. Vehicle Level Requirement Override is initially intended for single-player and authorized player-hosted sessions, subject to technical feasibility and validation. Individual skill editing is not part of this release commitment.

**Earn Faster. Level Faster. Drive What You Want.**

## v2.6.0 — To Be Determined

**Status: Future milestone; feature scope awaiting approval.** No additional features or dates are committed.

## Roadmap and release policy

- Approved releases have a fixed feature scope and release order. v2.0.2 is a documented interim update that brings customization, language accessibility and community support forward because 0.7.21 has no confirmed release date. The remaining v2.5.0 visual overhaul and v2.5.1 progression scope are unchanged. New gameplay suggestions are evaluated for future releases.
- A locked feature scope does not freeze development: compatibility, performance, stability, installer maintenance, security and critical bug fixes may continue as the game evolves. Any impact on the roadmap will be explained publicly.
- Features are not advertised as available until released. Planned features remain subject to technical feasibility and successful testing; any necessary scope change will be documented rather than silently removed or substituted.
- The planned v2.0.2 release is December 19, 2026 at 4:00 PM CST. No release date is committed for v2.5.0 until stable Motor Town 0.7.21 is available and validation is complete.
- Multiplayer support is feature-dependent and intended only for authorized sessions where permitted. Session limitations will be documented.
- Future versions will be added to this roadmap only after their scope is approved. Community suggestions are welcome but are not automatic release commitments.

## Official resources

- [Visual development roadmap](https://getzucked.github.io/TCM-Motor-Town-Essentials/roadmap.html)
- [Official website](https://getzucked.github.io/TCM-Motor-Town-Essentials/)
- [Public releases](https://github.com/GetZucked/TCM-Motor-Town-Essentials/releases)
- [User manual](https://getzucked.github.io/TCM-Motor-Town-Essentials/manual.html)
- [Official Discord](https://discord.gg/MJJ9Yveduk)

TCM is an independent community modification and is not affiliated with or endorsed by the game developer.
