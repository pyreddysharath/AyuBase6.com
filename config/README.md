# config/app-config.json: the switch panel for the Android app

One small file that lets you turn things on or off, or change a number, **without a Play update**.

## How it works
- The Android app reads it **about once a day**, when it opens or comes to the front (never more than once an hour if a try failed). The website does not use it.
- The last good copy is kept on the phone. **Offline, or if the file is missing or broken, the app uses that copy; with no copy it uses the built-in defaults.** The defaults are the values shown below, so nothing breaks.
- Every line is optional. A missing line, a wrong type (for example text instead of a number) or a number outside its range is ignored and the default is used. Numbers are kept inside the range shown.
- A change reaches a phone the next time it reads the file (up to a day). GitHub may also serve a copy up to about 5 minutes old.
- JSON cannot hold comments, so edit the values only. A comma mistake makes the whole file invalid (the app then keeps its last copy), so check the file after editing (for example by opening it in the browser from GitHub).

## What it can and cannot do
- It **only** switches the listed things on or off and changes the listed numbers.
- It **never** decides who has paid or what Premium means. That is Google Play and the app.
- It is public like the rest of this repository. Only someone who can write to the repository can change it, so keep two-step verification on for the GitHub account. It cannot change the app's code and cannot make a different APK.

## Lines

### `subscription` (the end of a paid plan)
| Line | Default | Range | What it does |
|---|---|---|---|
| `banner` | `true` | true / false | The footer banner for the grace after the end date and for a plan or trial that has ended (Subscribe, Back up). Off: no banner (locks, notices and the grace still work). |
| `graceDays` | `3` | 1 to 7 | Days Premium stays on **after the end date** of a Google Play subscription, for phones that are offline (a renewal may not be known yet) and as time to subscribe again. After it the plan ends: tabs become read-only and reminders and alarms pause. |
| `notice7Days` | `true` | true / false | Notice 7 days before the end (only for a subscription that will not renew, and for gifts). |
| `notice1Day` | `true` | true / false | Notice 1 day before the end (same rule). |
| `noticeEndDay` | `true` | true / false | The notice when the end date has come: "Subscription ended, subscribe within N days" or "Go online to confirm". |
| `noticeLastDay` | `true` | true / false | The notice on the last day of the grace: "Reminders pause tomorrow". |

The notice that says the plan **has ended and reminders are paused** is always shown (it cannot be switched off).

### `updates` (the "New version available" banner)
| Line | Default | Range | What it does |
|---|---|---|---|
| `banner` | `true` | true / false | The footer banner for a new Play version. Off: no banner (the App Update screen still works). |
| `checkEveryHours` | `1` | 1 to 72 | The app always looks for a new version each time it opens. This is the gap before it looks again when the person comes back to it from another app. |
| `hideDays` | `7` | 1 to 30 | Days the banner stays hidden after the person taps its X (a newer version shows it again). |
| `requiredCode` | `0` | 0 and up | Must-update. A Play version number (for example `95`). Anyone on an older build sees the update bar without the X until they update, even if they hid it before. `0` = nobody is forced. Set it back to `0` to switch it off (the app notices within a day). |
| `requiredText` | `""` | up to 40 letters | The words on the must-update bar. Blank = "Update required". |
| `requiredUntil` | `""` | date like `25-Dec-2026` | The must-update stops after this date. Blank = no end date: it lasts until the person updates or `requiredCode` is `0`. |

### `asks` (the questions the app asks about permissions)
| Line | Default | What it does |
|---|---|---|
| `notifications` | `true` | The "Notifications are off" sheet. |
| `exactAlarms` | `true` | The "Reminders on time" sheet (Alarms & reminders permission). |
| `fullScreenAlarms` | `true` | The full-screen alarms sheet. |
| `battery` | `true` | The "Keep reminders on time" sheet (battery: unrestricted). |

Android's own first "Allow notifications" pop-up is not affected.

## What the subscription messages look like
| When | Banner | Notice (phone) |
|---|---|---|
| Before the end (not renewing) | none | 7 days and 1 day before, 10 AM |
| End date, phone cannot reach Google Play | "Go online to confirm · N days left" | "Go online to confirm your subscription" |
| End date, Google Play says ended | "Subscription ended · N days left" + Subscribe | "Your subscription has ended. Subscribe within N days..." |
| Last day of the grace | "Last day · reminders pause tomorrow" | "Reminders pause tomorrow" (10 AM) |
| After the grace | "Subscription ended" (or "Free trial ended") + Subscribe, and Back up when the person has data or changed settings; no X | "Your subscription has ended. Reminders paused" |

During the grace the X hides the banner for the rest of that day. After the grace the banner stays. Tapping any lock makes it pulse once.

## After the plan has ended (read-only)
Tabs open to look; adding, editing and switches are locked; Backup & Restore, Settings, Help, Legal and Delete account stay open.
