# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.15.1] - 2026-12-11

### Fixed

- **Ready for Home Assistant 2027.12.** Home Assistant 2026.12 logs a warning that combined devices read their device details the old way, which stops working in 2027.12. They don't any more; nothing changes in how they look or work.

## [2.15.0] - 2026-12-05

### Changed

- **Combined devices are named "… (Combined)".** A combined device, its light (or switch, cover, lock or fan) and its entry on the integration page are now named after the first copy's device with " (Combined)" after it, such as "Family Room TV Lights (Combined)". Existing combined devices are renamed the next time Home Assistant starts; a name you gave the device yourself is kept, and entity IDs don't change.
- **Integrations can be put in any order.** **Combine devices** and **Change order** now show one dropdown per place (1st, 2nd, …) with the current order filled in, instead of checkboxes that kept the order you ticked them in. To move an integration up, pick it in an earlier place; pick **Don't use** to never send commands through one. Picking the same integration twice, or none, is refused with a message.

## [2.14.1] - 2026-12-04

### Fixed

- **Combined devices pick up lights and outlets that appear later.** When an integration that loads late (or a new device) added a light, switch, cover, lock or fan to one of a combined device's copies, the combined device was meant to be set up again to include it. It never was, and Home Assistant logged an error each time any entity was added. It now picks them up a few seconds later, as intended.
- **Ready for Home Assistant 2027.12.** The combined device's details are now built in the way Home Assistant expects from 2026.11, so it no longer logs a warning saying this will stop working in 2027.12.

## [2.14.0] - 2026-11-29

### Added

- **Combined devices.** For a link that is one device seen through several integrations (a curtain over Matter, Bluetooth and the cloud), **Combine devices** adds one device with one light, switch, cover, lock and fan in place of the copies, and hides the copies. Commands go through the integration you put first and move on to the next if it's unavailable or the device doesn't change. The state shown is whichever copy saw the last change, and commands are never copied to the other integrations, so nothing gets switched twice. A power strip gets one switch per outlet. Deleting the combined device shows the copies again. Links themselves work exactly as before.

## [2.13.5] - 2026-11-21

### Changed

- **Less work when devices change in ways that don't matter for linking.** A device getting a new firmware version, model, label or similar detail no longer makes Device Linker look for new suggestions, and only a change to a device's addresses or identifiers makes it check whether a link's address needs putting back. Renames, area changes, new and removed devices still trigger a fresh look, as before.

## [2.13.4] - 2026-11-20

### Fixed

- **Linked devices that become child devices.** From Home Assistant 2026.11, an integration can turn one of its devices into a child device (part of another device). Such a device can't carry a shared MAC address, so Device Linker now leaves it out of its links, suggestions and cleanup instead of running into errors when it tries to put the address back.

### Changed

- **Ruff 0.17.6.** Linting uses the current Ruff release.

## [2.13.3] - 2026-11-13

### Changed

- **Shown as a service.** Home Assistant now lists Device Linker as a service, since it has no hardware of its own.
- **Smoother updates.** Each kind of entity now tells Home Assistant how many updates it can take at once, as Home Assistant recommends. Nothing changes in how anything looks or works.

## [2.13.2] - 2026-11-10

### Changed

- **Install from the Marketplace by searching for Device Linker.** Home Assistant 2026.11 renames HACS to the Marketplace, so the install steps start by searching the Marketplace. Searching HACS stays for Home Assistant 2026.10 and older, and adding the repository as a custom repository remains the fallback.
- **Ruff 0.17.4.** Linting uses the current Ruff release.

## [2.13.1] - 2026-11-04

### Changed

- **Install from HACS by searching for Device Linker.** The repository is in the HACS default list, so the HACS steps start with that search. Adding it as a custom repository remains the fallback.

### Fixed

- **The setup step describes automatic linking as it works now.** It no longer says Device Linker links strong matches on its own. Automatic linking is off until you turn it on in **Matching settings**, and then it links only a shared MAC address, a hardware identifier, or an exact name of two or more words.
- **The repair's Learn more link opens the current section.** It pointed at a heading that 2.13.0 renamed. It now opens **How suggestions and automatic linking work**.

## [2.13.0] - 2026-11-04

### Changed

- **Automatic linking is off until you turn it on.** A new install, and an install that never saved **Link strong matches automatically**, leaves every match as a suggestion you confirm or a link you add with **Add link**. Device Linker does not write a MAC address or a shared ID onto another integration's device until you do one of those. If your suggestions store already has that setting saved, the saved choice is kept: on stays on, and off stays off. Turn it on under **Configure**, then **Matching settings**. The setting says that it edits devices from other integrations.
- **Similar names always ask first, even with automatic linking on.** Device Linker then links only a shared MAC address or hardware ID, or the same name of two or more words, such as Living Room TV. A similar name, such as Deck Camera and G4 Deck Camera, and a one-word name such as TV, stay suggestions you confirm. **Link similar names automatically** and **Automatic name similarity** are still in Matching settings and are saved with your other settings; they no longer link those names on their own. **Recheck automatic links** lists similar-name links an earlier version made, so you can take them out. Links you already have are not removed on their own.

### Security

- **Rescan suggestions and Reset dismissed and unlinked require an administrator.** Someone who is not an administrator can no longer run them. Reset dismissed forgets pairs you unlinked, so only an administrator should be able to do that.

## [2.12.0] - 2026-10-31

### Added

- **Integrations that can be in more than one link** (Matching settings). Devices from the integrations you choose here can go into more than one link with **Add link**. Use it when one integration has a single device for something that another integration splits into parts. For example, a Matter device for a pair of SwitchBot curtains can be in the right curtain's link and the left curtain's link. Each link puts its own address on the device, and deleting one link removes only that link's address.

## [2.11.1] - 2026-10-31

### Fixed

- **Confirmed links are easier to spot.** A confirmed link's name now starts with ✅, such as "✅ Boy's Bedroom Hub (4 Devices Linked)", so you can see at a glance which links Device Linker will never change on its own. The mark comes and goes as you tick or untick **Confirmed**.

## [2.11.0] - 2026-10-30

### Added

- **Devices with no address link through a shared ID.** When two devices have the same name apart from a tag like "(BLE)" or "(Cloud)", and neither has any address, they're linked with an ID made from the name, such as `office-ceiling-fan`. This covers SwitchBot Cloud devices and Bluetooth devices reached through a hub, like each channel of a relay switch. It happens automatically when automatic linking is on; otherwise the suggestion fills in the ID. A new **Link same names with a shared ID** setting turns it off.
- **One chip's Wi-Fi and Bluetooth addresses are suggested together.** ESP32-based devices use one address for Wi-Fi and the next one or two for Bluetooth, so UniFi and the device's own integration see different addresses. Devices whose addresses are that close are now suggested together, using the address from your most trusted MAC source. They're never linked automatically. A new **Match a device's Wi-Fi and Bluetooth addresses** setting turns it off.

### Changed

- **A clearer message when two devices can't share a link.** Home Assistant won't let two devices of one integration entry share an address or ID, such as two Cloud devices from one account. **Add link**, **Add devices to an existing link** and **Edit link** now name those devices and suggest putting them in separate links.

## [2.10.0] - 2026-10-30

### Added

- **Confirmed links.** **Edit link** has a new **Confirmed** tickbox. Device Linker never changes a confirmed link on its own, and its devices and address stay as they are until you untick it (in the same save is fine). Links you make yourself, add devices to, or accept from a suggestion start confirmed; automatic links start unconfirmed. Existing links follow the same rule.
- **Recheck automatic links.** A new choice under **Configure** lists the devices in automatic links that the current matching rules and your settings wouldn't link, with nothing ticked. Take out the ones you choose: the address Device Linker copied comes off, the pair is remembered so it isn't linked again, and a link left with only its main device is deleted. Links you made yourself, and confirmed links, are never listed.

### Changed

- **Devices can join a group Home Assistant already links.** When two devices share a MAC address on their own (UniFi and ESPHome for the same lamp), a device with the same name and no address, such as the Matter or Cloud lamp, is now linked to that group through the shared address, using the device from your most trusted MAC source. It's suggested once per group, or linked automatically for the same name. **Add link** also offers those devices as the main device.
- **The same name with a tag counts as exact.** "Guest Bedroom Left Lamp" and "Guest Bedroom Left Lamp (Cloud)" are an exact match, so they link automatically like any other exact name.
- **Turning off Include services leaves confirmed links alone.** Services are still taken out of unconfirmed automatic links.

### Fixed

- **Devices never suggested listed services.** The list in **Matching settings** offered every device, including services such as routines and the Ford Assistant helper. It now offers only devices, the same ones suggestions can use; services appear only with **Include services** on. Each device is shown with its integration.
- **A similarity setting of 1 let different names through.** Names were compared after dropping generic words like Light, Socket, Media and Remote, and brands, so "Family Room TV Light Socket", "Family Room TV Media" and "Garage Apple TV" all came down to "tv" and scored 100%. Now only names that are the same, apart from the area or a tag like "(Cloud)", score 100%, so a setting of 1 means just that. Close names like "MacBook Pro (Work)" and "Macbook Pro" score at most 99%.
- **Different kinds of device matched.** When both names say what kind of device they are and the kinds differ ("Light Socket" and "Media"), they no longer match. A brand on only one name ("Garage TV" and "Garage Apple TV") keeps the score at 90%, so it can be a suggestion but is never linked automatically.
- **"Alex's" counted as two words.** The "s" after an apostrophe is no longer a word, so two names sharing only a person's name aren't a strong match.
- **Two suggestions with the same title.** A suggestion to add a device to a link now names the device's integration, such as "Add Guest Bedroom Hub (switchbot_cloud) to …".
- **Preferred MAC address sources listed integrations you don't have.** Until you save the setting, only the default integrations that are installed are shown.

## [2.9.0] - 2026-10-30

### Added

- **Preferred MAC address sources.** A new list in **Matching settings** names the integrations you trust to report a device's real MAC address, most trusted first. Out of the box that's network integrations such as UniFi. When a link has a choice of addresses, the one from the first integration on the list is picked and listed first: in suggestions, in **Add link**, and in **Edit link**. When two devices in a match each have an address, the device from the trusted integration becomes the main device, so more matches can be linked without asking.

### Changed

- **Links have clearer names.** A link is now called, for example, "Boy's Bedroom Hub (4 Devices Linked)" instead of "Link Boy's Bedroom Hub to 3 devices". It's named after the device from your most trusted MAC source, else the device the address came from, without a tag like "(BLE)", and counts every device in it. Existing links are renamed, and the name updates whenever devices are added or removed or the preferred sources change.
- **Edit link names the integration of each address**, and lists addresses in your preferred order.

## [2.8.0] - 2026-10-30

### Added

- **Never suggest a device again.** Every suggestion now has a choice to skip it and stop suggesting one or both devices. No address is needed to decline. Those devices go on a new **Devices never suggested** list in **Matching settings**, where you can add devices or take them off to have them suggested again. You can still link them yourself with **Add link**.

### Fixed

- **Different brands were suggested together.** "Family Room TV (Google Cast)" was offered with "Family Room Apple TV". When each name has a brand and the brands differ, the names are no longer a match. A brand on only one of the names can still match.
- **"Family Hub" was suggested with "Kitchen Hub".** When a name shared only one word with another, any extra word was ignored, so "Kitchen Hub" in the Kitchen ("hub") matched "Family Hub" at 100%. An extra word now counts unless it's filler like a model code ("Deck" and "G4 Deck" still match), or the names share two or more words.
- **Cleanup problems show in the log.** When Home Assistant refuses to remove an address, Settings > System > Logs now says which address, which device, and why. If cleaning up fails for any other reason, it stops with a message pointing to the log instead of "Unknown error", and the full details are logged under Device Linker.

## [2.7.1] - 2026-10-30

### Fixed

- **Cleaning up leftover addresses failed with "Unknown error".** Home Assistant won't remove the only address a device has, and ESPHome and UniFi devices often have nothing else. Those addresses are no longer offered, since they belong to the device itself. Addresses only shared with a service, such as a routine linked to its device, aren't offered either. If Home Assistant still refuses one, the others are removed anyway and the result names the device it refused. Each address now also shows the integration of the devices it's shared with.
- **Devices matched only because both names end in (BLE).** Words that say how a device connects (BLE, Bluetooth, Cloud, Matter, Zigbee, Wi-Fi) no longer count when names are compared. "Family Room Lights (BLE)" was suggested with "Family Room Air Purifier (BLE)" at 100%. The same device under two connections, like "Air Purifier (BLE)" and "Air Purifier (Cloud)", still matches. A suggestion to add a device to a link now also says why it matched.

## [2.7.0] - 2026-10-30

### Added

- **Add devices to an existing link.** **Add link** has a new choice, **Add devices to an existing link**: pick the link, then the devices to add, and they get the link's MAC address or ID. It shows once you have a link. Devices already linked to another device, and devices from an integration already in that link, aren't listed.
- **See which devices are left out, and why.** **Add link** now names the devices it doesn't list because they're already linked, with the link each one is in, or "linked by Home Assistant" when it shares an address or ID with another device on its own. It names up to five, then says how many more.
- **Each MAC address says where it came from.** When a suggestion or **Add link** offers MAC addresses to share, each one now shows the device and integration it came from, such as "Family Room speaker (unifi)".

## [2.6.0] - 2026-10-30

### Added

- **Suggestions can add a device to an existing link.** A device that isn't linked yet but matches a device already in a link is now offered as **Add X to Link Y?**, so it's clear it joins that link. It works whichever device in the link it matched, and for links with a typed MAC address or a shared ID too. Each Discovered entry is now titled with the devices it's about.

### Fixed

- **Linked devices aren't offered again.** A device that's already linked to another device is no longer offered for a new link: not in **Add link** (as the main device or a device to link), and not as a suggestion or an automatic link. That covers devices Device Linker linked and devices Home Assistant already shows as linked (a shared MAC address or ID). When you edit a link, its own devices are still listed.
- **Linking from Discovered updates the other suggestions.** Once two devices are linked, suggestions with either of them are removed from Discovered. A suggestion that was already open when that happened stops and says it no longer applies.
- **Turning off Include services takes effect right away.** Services are taken out of automatic links as soon as you save the setting, instead of at the next restart. Saving any setting looks for suggestions again.

## [2.5.1] - 2026-10-30

### Fixed

- **Turning on MAC matching no longer fails with "Unknown error".** Some integrations register a device with a number, or more than two parts, as its identifier. Device Linker crashed when it compared those, so saving **Matching settings** failed and suggestions stopped updating. Those identifiers are now handled, and saving the settings always succeeds; a problem during the rescan that follows is written to the log instead.

## [2.5.0] - 2026-10-30

### Added

- **Include services** under **Matching settings** (off by default). Turn it on to let services, such as Daily Routine routines and Music Assistant players, be suggested, linked automatically and chosen in **Add link** like any other device. While it's on, automatic links that include a service are kept.

### Fixed

- **Music Assistant players are no longer offered or linked.** Music Assistant is a service, but it registers each player as an ordinary device, so Device Linker still suggested them and listed them in **Add link** and **Edit link**. Every device of a service integration is now treated as a service and left out, unless **Include services** is on. Automatic links that already include one lose it the next time Home Assistant starts; links you made yourself are left as they are.

## [2.4.1] - 2026-10-30

### Changed

- **Links no longer have a device of their own.** The device added in 2.2.0 for each link also appeared under **Linked devices** on every device in the link, which was clutter rather than help. Those devices are removed the next time Home Assistant starts. The links themselves are unchanged, and you still edit them from the Device Linker entry.

## [2.4.0] - 2026-10-30

### Added

- **Clean up leftover addresses.** **Configure** on the Device Linker entry now offers **Clean up leftover addresses**, next to **Matching settings**. It lists MAC addresses and shared IDs that are still on a device but that no link uses there any more, for example after deleting a link made before 1.3.0, which didn't record which devices it changed. Each one shows the other devices that share it. Tick the ones to remove.

### Changed

- **Configure** opens a short menu: **Matching settings** holds the settings that used to open straight away.

## [2.3.0] - 2026-10-30

### Changed

- **Only devices are linked, not services.** Services are what integrations add next to your devices, such as a Daily Routine routine or the Ford Assistant helper for your car. They are no longer suggested, linked automatically, or offered in Add link, even when a routine is named after the curtains it closes. Automatic links that already include a service lose it the next time Home Assistant starts. Links you made yourself are left as they are.

## [2.2.0] - 2026-10-30

### Added

- **Link with something other than a MAC address.** When the devices have no MAC address in common, type another ID they share, such as a serial number or a VIN. Every device in the link gets it, and Home Assistant shows them as linked devices. Something that looks like part of a MAC address is refused, so a typo doesn't turn into an ID.
- **Each link shows its main device.** Every link now has a small device, named after its main device, listed under the link on the Device Linker page. Open it to reach the main device and each linked device in one click.

### Fixed

- Devices that Home Assistant already shows as linked, because they share an identifier or a connection (such as the Ford integration and Ford Assistant, which both use the VIN), were suggested as a new link. They aren't any more, and **Add link** refuses a device that's already linked to the main device, naming it.

## [2.1.0] - 2026-10-30

### Changed

- **Edit link shows where the MAC address came from.** The device list now includes the main device, the one the address came from, and each address in the MAC address list is shown with the device that has it. Choosing a different device's address makes that device the main device, so you can switch which address a link shares without deleting it.

## [2.0.1] - 2026-10-30

### Changed

- **Install from the Marketplace.** The README now explains how to install from the Marketplace that replaces HACS in Home Assistant 2026.11, with its own button. The HACS steps stay for Home Assistant 2026.10 and older, and an install you already have moves over by itself.

## [2.0.0] - 2026-10-30

### Added

- **Link similar names automatically** under **Configure** (on by default). Names that are the same device with an extra word are linked without asking, even when one side has no area: Front Driveway and Front Driveway Camera, Deck and G4 Deck Camera, Mamaroo and 4moms Mamaroo. The extra words must be device words like camera or light, numbers, or model codes. Names that differ by a brand or a place, like Living Room TV and Living Room Apple TV, or Garage Door and Garage Camera, still ask first.

### Changed

- Device Linker is now one entry with every link listed under it, instead of one entry per link. Add a link with **Add link** on the Device Linker entry, change one with **Edit link**, and delete one from its menu. Automatic links and confirmed suggestions appear in the same list.
- Your existing links move under the one entry the first time Home Assistant starts with 2.0.0. Devices, MAC addresses and titles are kept, and nothing is unlinked. The separate entries disappear. Going back to 1.x after this needs the links set up again.
- **Configure** is on the Device Linker entry and holds only the matching settings. Changing a link's devices or MAC address is now **Edit link** on that link.
- Confirming a suggestion adds a link under the Device Linker entry instead of creating a new entry.

## [1.3.0] - 2026-10-28

### Added

- Strong matches are linked automatically. A shared MAC address or hardware identifier, and an exact device name of more than one word, become a normal Device Linker entry (`Link <device> to N devices`) instead of a discovered integration you have to confirm. Several devices that share one anchor are grouped onto that one entry. A fuzzy name is linked when both devices are in the same area, they share at least two distinctive words, and the score reaches the automatic threshold. A single shared word stays a suggestion.
- **Configure** has **Link strong matches automatically** (on by default) and **Automatic name similarity** (default 0.95, from 0.5 to 1). Name similarity for suggestions is still there. Both sliders apply to every entry.
- Each entry records whether it was created automatically or by hand. Automatic entries show up in the **Suggestions** sensor and in diagnostics.
- A repair lists the devices that were linked automatically.
- **Reset dismissed and unlinked** forgets ignored suggestions and pairs you separated, then looks again.
- The **Suggestions** sensor records when the last scan finished, including when the count stays at 0.

### Changed

- Name matching no longer requires both devices to be in the same area. A device with no area, which is common for a UniFi client, can match a device in a room or another device that also has no area. Two devices that are each assigned to a different area are still not matched on name alone. Automatic linking is stricter: a missing area is linked only when the full name matches and the name is more than one word, so an unassigned device called TV is not linked to every TV.
- An exact name always matches, including when the name is only an area plus a generic word such as "light".
- Area names are ignored as whole words. An area called Room does not change a device named bedroom.
- Devices in the same area are still suggested when neither has a MAC address. Other name pairs are compared when at least one of them has a MAC, so a large list of devices without an address is not compared with itself.

### Fixed

- Suggestions stayed at 0 when the devices that should be linked were the same name and only one of them had a MAC, because UniFi devices often have no area and name matching skipped any device without one.
- A MAC address Device Linker copied onto a device is not used as the anchor for a later match. The device that already had the address stays the anchor.
- The integration scans again after Home Assistant has finished starting, so devices registered while other integrations are still setting up are included. Device registry creates, updates, and removals still schedule one scan after a short delay.

## [1.2.1] - 2026-10-28

### Fixed

- hassfest accepts the integration manifest again. The minimum Home Assistant version stays 2026.8, recorded in hacs.json.

## [1.2.0] - 2026-10-28

### Added

- Device Linker can suggest devices to link. A shared MAC address or hardware identifier (a UniFi client and the Shelly, ESPHome, or TV device for the same hardware, including a Zigbee address or serial number) is suggested first, even when the devices are in different areas. The suggestion says so when the areas differ.
- Devices in the same area with similar names are suggested when they are not a hardware match. Generic words such as light, switch, sensor, and plug, the area name, and common brand names are ignored. Name similarity defaults to 0.8 and can be changed under **Configure**.
- Suggestions show up as discovered integrations (**Link X with Y?**). Confirm adds the MAC connection. **Ignore** dismisses that pair permanently.
- A **Suggestions** sensor and diagnostics list each suggestion with its reason (MAC address, hardware identifier, or name) and score. The **Rescan suggestions** action looks again.
- **Configure** can turn MAC and identifier matching, and name matching, on or off.

### Changed

- The README follows the same layout as the other bisman-automations integrations: the icon, the badges, a button that opens this repository in HACS, a button that starts setup, and troubleshooting steps for diagnostics and debug logs.
- Manual installation matches the release archive. Unzip `device_linker.zip` into `config/custom_components/device_linker/`.
- The integration icon has a dark-theme version, so the chain stays visible on a dark background.
- The oldest Home Assistant this integration tests is 2026.8.3, the newest 2026.8 release, matching the Home Assistant 2026.8 minimum.

## [1.1.1] - 2026-10-28

### Fixed

- Fix the Configure flow crashing while building device options.
- Show selected device names on the MAC confirmation and edit screens.
- Name the device that already owns a conflicting MAC address.
- Include integration brand images in the release archive.

## [1.1.0] - 2026-10-28

### Added

- Link multiple device registry entries to one main device and shared MAC address.
- Edit the MAC address and linked device selection from the integration options.
- Unlink deselected devices while preserving MAC connections Device Linker did not add.
- Keep existing 1.0.0 entries editable through a backward-compatible settings reader.

## [1.0.0] - 2026-10-27

### Added

- Initial HACS release.
- Link two existing Home Assistant devices by adding their shared MAC connection.
- Select a target device, then choose a peer device or manual entry.
- Offer a selected peer’s registered MAC address for confirmation, with manual entry as a fallback.
- Restore the link when the owning integration refreshes the device registry entry.
- Preserve links during config-entry unloads and remove links when the Device Linker entry is deleted.

[2.15.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.15.0...v2.15.1
[2.15.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.14.1...v2.15.0
[2.14.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.14.0...v2.14.1
[2.14.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.13.5...v2.14.0
[2.13.5]: https://github.com/bisman-automations/ha-device-linker/compare/v2.13.4...v2.13.5
[2.13.4]: https://github.com/bisman-automations/ha-device-linker/compare/v2.13.3...v2.13.4
[2.13.3]: https://github.com/bisman-automations/ha-device-linker/compare/v2.13.2...v2.13.3
[2.13.2]: https://github.com/bisman-automations/ha-device-linker/compare/v2.13.1...v2.13.2
[2.13.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.13.0...v2.13.1
[2.13.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.12.0...v2.13.0
[2.12.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.11.1...v2.12.0
[2.11.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.11.0...v2.11.1
[2.11.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.10.0...v2.11.0
[2.10.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.9.0...v2.10.0
[2.9.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.8.0...v2.9.0
[2.8.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.7.1...v2.8.0
[2.7.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.7.0...v2.7.1
[2.7.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.6.0...v2.7.0
[2.6.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.5.1...v2.6.0
[2.5.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.5.0...v2.5.1
[2.5.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.4.1...v2.5.0
[2.4.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.4.0...v2.4.1
[2.4.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/bisman-automations/ha-device-linker/compare/v2.0.1...v2.1.0
[2.0.1]: https://github.com/bisman-automations/ha-device-linker/compare/v2.0.0...v2.0.1
[2.0.0]: https://github.com/bisman-automations/ha-device-linker/compare/v1.3.0...v2.0.0
[1.3.0]: https://github.com/bisman-automations/ha-device-linker/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/bisman-automations/ha-device-linker/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/bisman-automations/ha-device-linker/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/bisman-automations/ha-device-linker/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/bisman-automations/ha-device-linker/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/bisman-automations/ha-device-linker/releases/tag/v1.0.0
