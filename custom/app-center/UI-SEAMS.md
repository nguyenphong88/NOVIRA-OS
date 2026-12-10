# Actual UI seams for the next CustomOS adapter

Inspected pinned App Center `2ff73bb661424c253ba75f758a4896db6b18abd5` (1.2.0). Source-based seam record. The optional build_ui.py adapter now implements the four UI module/desktop changes, local provider, offline picker and filtered optional step links described below; actual installed GTK acceptance remains NOT RUN. Other residual help/Windows-link/export/import wording remains a separate gate.

| Owning source under usr/lib/python3/dist-packages/caramos_app_center | Existing behavior | Smallest useful change |
|---|---|---|
| ui/app.py:87 | `GLib.set_application_name` uses translated CaramOS App Center; `APP_ID` is stable D-Bus identity | Read display name from root-owned CustomOS brand data, retain technical application ID/desktop routing until migration tested |
| ui/window.py:61 | Window title is CaramOS App Center | Same centralized display-name accessor |
| ui/common.py:29,54,298 | SYSTEM_LOGO/logo_path()/logo() select CaramOS PNG | Prefer CustomOS original SVG path from branding package, keeping upstream fallback and attribution |
| ui/shell.py:24 | about_dialog hardcodes CaramOS name/icon and Vietnam Linux Family developer | CustomOS display name/icon and maintainers plus explicit upstream GPL attribution/source link; retain required notices |
| usr/share/applications/caramos-app-center.desktop | Start Menu label/icon uses CaramOS | Reversible package-owned desktop-entry diversion retaining original Exec, actions, MIME/D-Bus routing; never blanket-replace all CaramOS identifiers |
| ui/window.py:220 | `_apps_api` creates external AppsApi with network cache | Inject a reviewed root-owned local catalog provider implementing only the read methods the existing search UI needs; do not replace helper/install backend |
| ui/window.py:428 | show_wizard refuses to display even local packaged recommendations while offline | Allow rendering local picker offline; keep actual download failure/retry at installation stage, don't lie about network availability |
| ui/window.py:483 | `_prefetch_when_online` prefetches external site's metadata as soon as online | Disable external prefetch under CustomOS local-catalog policy; future opt-in source remains explicit |
| ui/search.py:_ask_categories/_run/_browse_content | Calls api.categories, featured_only/home_picks, search; catalog matches are merged before remote items | A local read-only provider can expose only vetted entries/category data. Filter LO/WPS/CaramOS Business in browse/search results without removing installed-inventory metadata. Keep installed page using inherited inventory/detection |
| catalog.py:24,456 and steps web_category/link | More-apps URLs and category links point at VNLF site | Remove optional external promotional navigation in CustomOS mode. Do not change recipe official download origins; preserve explicit user-facing upstream attribution separately |

No supported config seam currently controls all of these. A narrowly versioned adapter should use a checked patch set applied to exact upstream file hashes at **package build time**, producing root-owned modules with package-owned diversions. Fail on source drift rather than broad string replacement or a runtime monkeypatch of privileged modules. A cleaner maintained small upstream extension would expose the centralized brand accessor and API provider hook; until available, record each patch and pin1.2.0. Only UI modules need branding changes; helper.py/helper_actions.py/protected.py/Polkit remain unchanged.

The local provider is the natural consumer of a future separately signed catalog, but static packaged data and unsigned inherited API cache do not meet the signed-catalog requirement by themselves. Schema/backend allowlist and signed-version/LKG importer must be complete before network-updated CustomOS catalog is accepted. Do not enable the original web API merely to make offline UI pass.

Also review problem.py help/report integration and ui/applist_actions.py export/import wording before claiming all support/telemetry/promotion routes isolated; changing an app title alone cannot do that. No upstream issue/message is sent by this work.
