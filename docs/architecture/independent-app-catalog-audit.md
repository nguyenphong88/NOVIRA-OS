# Independent application catalog: source audit và thiết kế

Ngày 2026-12-09, Asia/Saigon. Căn cứ: addendum `C:\Users\phong\.codex\attachments\73003bdf-6ca3-4060-b058-f2a8bdd011c2\Pasted text.txt`, source App Center đã pin `2ff73bb661424c253ba75f758a4896db6b18abd5`. Đây là **audit và thiết kế đề xuất**, chưa phải tính năng đã triển khai. Không sửa executable, submodule, catalog, recipe hoặc build pipeline trong bước này. Baseline ISO vẫn là cổng trước implementation.

## Source hiện tại: đường đi và quyền sở hữu

Mọi đường dẫn trong bảng tính từ `packages/caramos-app-center/`.

| Thành phần thực tế | File sở hữu và hành vi đã đọc |
|---|---|
| Catalog dữ liệu | `usr/share/caramos-app-center/catalog.json`: catalog, categories, first-run steps cùng một file, schema 1 |
| Model/parser/loader | `usr/lib/python3/dist-packages/caramos_app_center/catalog.py`: `App`, `Catalog`, `_parse_app`, `parse_catalog`, `load_catalog`, `data_dir`; root path `CATALOG_FILE`, `RECIPE_DIR`, `ICON_DIR` cố định |
| UI entry | `usr/lib/python3/dist-packages/caramos_app_center/ui/app.py:main` đọc `load_catalog(data_dir()/"catalog.json", recipe_dir=None)` trước khởi tạo GTK; lỗi catalog làm thoát, chưa fallback |
| Inventory entry | `usr/lib/python3/dist-packages/caramos_app_center/inventory.py:main` nạp catalog độc lập theo `data_dir`; `scan` kết hợp package database, launchers, Flatpak, services, catalog |
| Web app entry | `usr/lib/python3/dist-packages/caramos_app_center/webview.py:main` nạp cùng catalog; không chỉ UI chính cần chuyển loader |
| Root helper entry | `usr/lib/caramos-app-center/caramos-app-center-helper`: Python `-I`, sys.path hệ thống cố định; gọi `caramos_app_center.helper.main` |
| Root dispatch | `usr/lib/python3/dist-packages/caramos_app_center/helper.py:main`: yêu cầu euid 0, nạp `load_catalog(CATALOG_FILE, RECIPE_DIR)`, flock `/run/caramos-app-center.lock`, dispatch. Không dùng `data_dir()` hay user env để chọn catalog |
| Privileged policy | `usr/lib/python3/dist-packages/caramos_app_center/helper_actions.py` kiểm tra request, package/service verbs; `protected.py` + `usr/share/caramos-app-center/protected.json` giữ policy khóa package/service và mô phỏng removal |
| Recipes | `usr/share/caramos-app-center/recipes/` là code đóng trong package; `helper.py:_recipe` chỉ chạy `[fixed_recipe_path, action]` với fixed `RECIPE_ENV`. `recipes/lib/common.sh` cung cấp download, APT install/remove. Không phải backend remote shell |
| First-run/plan | `usr/lib/python3/dist-packages/caramos_app_center/plan.py`, UI `ui/window.py` dùng App/Catalog đang nạp; `ui/common.py` đọc icons/style từ data_dir |
| Nhận diện đã cài | `usr/lib/python3/dist-packages/caramos_app_center/classify.py`: `catalog_groups`, `build`; sau catalog vẫn gom Flatpak/AppImage/deb và launcher chưa được claim |
| Import/export | `usr/lib/python3/dist-packages/caramos_app_center/applist.py`: `plan_import` báo `unknown-app` nếu ID catalog cũ không còn; không tự gỡ |
| Website discovery | `usr/lib/python3/dist-packages/caramos_app_center/apps_api.py`: API/index HTTPS cho Tìm ứng dụng; `ui/search.py` hiển thị. Đây là nguồn discovery khác với local install catalog |
| Package ownership | `debian/control`, `debian/install`: hiện một package `caramos-app-center` chứa toàn bộ `usr/share/caramos-app-center`, executable, Python, polkit, icons/style và catalog |

`CARAMOS_APP_CENTER_DATA` chỉ override data_dir cho development/UI; nó không được trở thành đường dẫn metadata tin cậy cho root helper. Không đổi toàn bộ data_dir để tách catalog vì sẽ kéo theo stylesheet, protected/classify/explain policy, recipes và assets khác.

## Trust model và giới hạn thực tế

Parser hiện kiểm tra schema bằng `data.get("schema")==1`, ID regex, duplicate app ID, một trong flatpak/recipe/apt/preinstalled/web, tên package, tên recipe, recipe file executable khi được cung cấp recipe_dir, text vi/en, category references, step/default references, một số detect paths và URL web. Nó chưa là validator schema mới đầy đủ: chưa có catalog release version, min/max client, architectures, hidden/deprecated lifecycle, declared application version, official-source manifest, checksum/signature catalog hay kích thước JSON giới hạn trong `load_catalog`. Không được thêm các trường mới rồi coi như đã được enforce; nhiều unknown fields hiện không được tiêu thụ.

Root helper tin file root-owned do package phân phối và code recipe được cài từ package. Loader hiện không tự xác minh detached signature, ownership/mode/symlink hoặc anti-rollback. Tính tin cậy hiện đến từ đường phân phối/cài package và đường dẫn cố định, không phải JSON signature. APT/Flatpak backend có cơ chế xác thực riêng; `install_deb` của recipe không thay thế yêu cầu checksum/signature cho file tải trực tiếp.

Polkit `usr/share/polkit-1/actions/net.vietnamlinuxfamily.caramos-app-center.policy` chỉ cho active session `auth_admin_keep`, inactive/other denied. UI gửi ID, root tra catalog; không gửi command hay recipe path. Giữ nguyên Python isolation, input validation, package protections, lock và simulation. Chuyển catalog sang nguồn độc lập phải giữ các ranh giới này.

## Cache hiện có không phải signed catalog cache

`apps_api.py` dùng `https://apps-api.vietnamlinuxfamily.net`, index `https://apps-media.vietnamlinuxfamily.net/data/v1/index.json`; `_drop_install_commands` xóa `install_command` khỏi dữ liệu trước parse/cache. Backend cài thực tế vẫn là catalog có sẵn hoặc Flatpak ID được kiểm tra; không thi hành shell từ website.

`ApiCache` đặt tên file bằng SHA256 key URL, ghi tempfile rồi os.replace, fresh TTL 1 giờ, stale tối đa 7 ngày, retry index 5 phút, tổng cache mặc định 50 MiB; có giới hạn JSON/icon và allowlist host. Hash tên cache không phải chữ ký nội dung. Cache này user-writable, không có trust/anti-rollback catalog và hết hạn hữu hạn; không dùng nó làm install authority hoặc LKG hệ thống.

`scan_cache.py` cũng là cache tối ưu inventory có thể bỏ qua khi lỗi, không nguồn tin cậy. Không đưa dữ liệu từ scan/discovery cache vào root catalog hoặc để root đọc user cache.

## Extension nhỏ nhất đề xuất cho 0.1

Chọn **catalog package dữ liệu qua signed APT repository**, chưa triển khai HTTP signed feed/web admin. Cập nhật riêng package này không cần ISO mới, kernel mới hay cập nhật executable khi chỉ thêm/sửa/ẩn metadata phù hợp contract hiện có. Không tạo server backend riêng.

Các tên/path sau là **đề xuất mới**, chưa có trong source:

| Package đề xuất | Quyền sở hữu |
|---|---|
| `customos-app-center` | executable/helper, parser/schema, typed backend registry, audited ArtCraft adapter, policy/protected rules, polkit, UI/style. Bản fork/patch tối thiểu của App Center hiện có, không viết lại |
| `customos-app-catalog` (`Architecture: all`) | JSON metadata, category/step metadata, sanitized local icons và manifest version/digest; không recipes, Python module, unit service, shell command hoặc arbitrary postinstall hook từ catalog |
| `customos-archive-keyring` | public APT key(s), rotation policy; sources stanza dùng Signed-By riêng, không apt-key/global trust |

Data candidate ở `/usr/share/customos-app-catalog/catalog.json`; executable-owned promotion routine lưu active/LKG immutable generations dưới `/var/lib/customos/app-catalog/`, root-owned directories 0755, data 0644. Mỗi generation gồm manifest + catalog + assets + digest; active pointer atomic, không user-writable. Giữ ít nhất active và previous valid generation; giới hạn tổng dung lượng, không xóa generation transaction đang giữ.

Để không cần HTTP signature layer thứ hai, APT phải verify InRelease/Release.gpg + Packages hash + DEB hash, đúng Signed-By/channel và release freshness trước tải/cài. Không `trusted=yes`, allow-unauthenticated hoặc key tải tự động từ catalog. Một `.deb` tải rời không được mặc nhiên coi là ký; nếu offline import package thì cần signed repository metadata/artifact chain đã xác minh. Signed APT package là kênh có quyền root; repository signing authority là trust boundary, không sandbox. Catalog DEB phải được review để chỉ mang data, maintainer code nếu cần activation phải là wrapper cố định đã review gọi validator của executable, không script sinh từ JSON.

Activation xảy ra sau package transaction thành công và validation toàn bộ candidate, trong lock riêng phối hợp update transaction. Candidate lỗi không thay active/LKG. UI/helper/inventory/webview đều dùng cùng shared loader active snapshot (root helper luôn fixed path, không environment override). Không copy JSON vào file upstream do package khác sở hữu, tránh dpkg overwrite/diversion không cần thiết. Chuyển package ownership phải có upgrade test và versioned Depends/Breaks/Replaces chính xác ở những file thật sự đổi chủ; không để hai package sở hữu cùng path.

Cài executable trước với bootstrap catalog đã validate đóng trong ISO, rồi catalog package riêng. Nếu executable mới chưa hỗ trợ schema candidate, giữ active cũ và báo cần nâng cấp App Center; không tự nâng toàn bộ OS. Catalog package không được đổi policy bảo vệ package hoặc thêm arbitrary backend. ID recipe chỉ tham chiếu registry/recipe code đã có, fixed path. Backend mới hoặc sửa hành vi root cần executable package update có review.

### Contract metadata đề xuất

Phân biệt ba version: catalog package version (DPKG ordering), catalog schema integer (strict accepted set), application offered version (upstream version, không thay package version). Manifest có catalog_id, channel, release sequence/version, build timestamp, min/max supported client/schema; các trường này không phải shell expressions. Không để app version giả định `latest` nếu release chưa kiểm tra.

App record cần stable ID, name/vi-en summary/category/icon, backend enum + validated targets, architecture list theo DPKG (`amd64` cho CustomOS; không nhầm asset `x86_64`), compatibility typed constraints (OS base, min client, dependency versions, graphics/input limitations), official publisher/source URL và allowed download origin, offered version, checksum/signing identity khi backend có artifact tải trực tiếp, featured, hidden, deprecated + lý do và replacement ID tùy chọn. Cho phép category/metadata/icon update độc lập; reject duplicate IDs/categories/steps, dangling references, wrong types, traversal/absolute asset paths, unexpected executable fields, oversized JSON/icon và unsupported schema.

Chỉ store compatibility data đã kiểm chứng; unknown không biến thành PASS. Helper enforce architecture/compatibility/installability một lần nữa lúc thao tác, không chỉ disabled button UI. Catalog được ký không biến mọi URL thành official source: trust policy executable cố định publisher/host/redirect constraints, không chấp nhận file://, http://, remote command, shell fragment, user URL hoặc key mới từ metadata. Registry v0.1 chỉ cần thêm audited ArtCraft installer, tái dùng APT/Flatpak hiện có.

ArtCraft adapter code thực hiện tải release/version/architecture đúng nguồn, verify SHA256 và chữ ký/key identity, kiểm tra DEB Package/Architecture/Version, rồi APT install; metadata không định nghĩa command. Catalog-only update có thể đổi version/hash trong contract đã review, nhưng không đổi tên package hay allowed publisher tùy ý. Chưa có adapter này trong upstream: tích hợp vẫn PENDING sau baseline.

### Offline/LKG, lỗi và lifecycle

Offline: luôn đọc active LKG đã validate từ disk; hiển thị version và stale/offline status. Listing, Installed và mở app có sẵn vẫn hoạt động không Internet. Cài artifact chưa cache khi offline phải báo cần mạng. Không nhầm signed APT repository expiry (chặn nhận metadata mới) với tuổi catalog đã được cài hợp lệ (vẫn đọc offline); artifact/security eligibility có thể chặn thao tác mới mà không xóa listing đã cài.

Invalid signature, malformed JSON, unknown schema, version downgrade/replay, architecture/client mismatch hoặc asset hỏng: candidate bị reject/quarantine với log lý do; không overwrite LKG, không fallback sang unsigned API. Không có active hợp lệ thì dùng bootstrap đã đóng trong executable/ISO; nếu bootstrap cũng lỗi, hiển thị lỗi catalog rõ ràng và khóa catalog installs. Inventory và launch ứng dụng đã cài nên vẫn dùng package/launcher scan; loader lỗi không nên khiến toàn bộ App Center thoát như hiện tại.

Hidden: bỏ khỏi Suggested/Search/featured/deep-link cài mới, nhưng retained metadata cho Installed/Open/Remove. Deprecated: hiển thị cảnh báo và replacement, không auto-uninstall/migrate tài liệu, không tự update sang app khác. Phân biệt deprecated với security-blocked: block install/update mới nếu policy yêu cầu, vẫn giữ kiểm soát gỡ an toàn. Hard removal khỏi catalog không chạy remove/purge/autoremove hoặc cleanup home.

Giữ root-owned retired metadata/receipt tối thiểu để app từng cài vẫn nhận diện và biết package/Flatpak ownership. Receipt chỉ là identity/display/history, không lưu command hay secret, và không tạo quyền chạy recipe cũ đã xóa. Với app bị loại hoàn toàn, scan package/launcher/Flatpak vẫn thấy app; thao tác package removal đi qua protections hiện có. Web/AppImage recipe riêng cần test tombstone rõ vì generic inventory không đảm bảo mọi launcher còn đầy đủ metadata. Import `.caramos-apps` với retired ID báo đã cài/không còn được cung cấp thay vì tự cài app thay thế.

UI giữ một generation/digest cho suốt install plan; helper lấy cùng active under lock và so digest/version trước chạy. Active đổi giữa lúc user chọn và xác thực thì refresh/reconfirm, không âm thầm thực thi target mới dưới cùng ID. Journal ghi old/new catalog version/digest, kết quả verify/activate, lỗi; không ghi PIN, token, secret, nội dung tài liệu. Rollback catalog data không tự downgrade app binaries; rollback sequence cần explicit trusted authorization, không chấp nhận replay từ mạng.

## Test seams và phân công module sau baseline

| Chủ module đề xuất | File/source seam hiện có | Kiểm thử cần thêm hoặc mở rộng |
|---|---|---|
| App Center agent | `catalog.py`, `ui/app.py`, `inventory.py`, `webview.py`, `ui/common.py`, `ui/search.py`, `ui/window.py`, `plan.py`, `applist.py`, `classify.py` | `tests/test_app_center_catalog.py` (`ValidationTests`), `test_install_links.py`, `test_app_center_logic.py`, `test_applist.py`, `test_inventory.py`, `test_classify.py`: schema/version/architectures/hidden/deprecated/removed app, UI-helper generation mismatch |
| Security/core agent | executable-owned catalog activation/loader module mới; `helper.py`, `helper_actions.py`, `protected.py`, `debian/control`, `debian/install` | `test_helper_actions.py`, `test_protected.py`, `test_app_center_packaging.py`: untrusted path/env/symlink, executable metadata refused, lock, active atomicity, root helper never reads user cache, package ownership transition |
| Catalog maintainer | package data mới; không sửa recipes/helper | validator fixtures: add/edit/hide/category/icons/featured, invalid targets, duplicate IDs, retired/tombstone semantics, catalog-only package upgrade không đổi executable |
| QA/release agent | VM/APT repository fixture, package transactions | invalid InRelease/key/hash, expired repo, offline LKG, malformed/incompatible candidate, interrupted download/activation, rollback/replay, old→new và skip versions, installed app survives hard removal; kiểm tra apt/dpkg audit clean |

`test_apps_api.py` có seam FakeOpener/Clock và tests strip install_command/cache/stale/malformed; tận dụng kiểu injection đó cho validator/fetch fixtures, không đổi website cache thành trusted catalog. `scan_cache.py` atomic replace là tham khảo cơ chế ghi, không kế thừa chính sách bỏ qua lỗi cho activation quan trọng. Tests phải chứng minh hành vi từ chối và bảo toàn active/installed apps, không chỉ assert constants hoặc đường dẫn.

Không nhiều agent sửa cùng parser/helper/packaging đồng thời. App Center agent owns parser/UI; Security/core review root policy và package ownership trên commit riêng, QA dùng fixtures riêng. Master tích hợp sau baseline và review diff. Tài liệu này không cấp quyền publish repository/signing key; hạ tầng signed APT có thể chuẩn bị và kiểm thử local trong VM, public publication cần project owner.

## Trạng thái

Source audit: DONE. Kiến trúc trên: PROPOSED. Catalog split, signed repository, shared LKG loader, lifecycle/architecture/schema extension và ArtCraft adapter: NOT IMPLEMENTED. Test execution của các thay đổi này: NOT RUN. Không đánh dấu acceptance 0.1 đạt chỉ nhờ tài liệu.
