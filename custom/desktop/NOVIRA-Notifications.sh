#!/bin/bash
set -eu
cd -- "$(dirname -- "$0")"
case ${LANGUAGE:-${LANG:-en}} in
    vi*) title='Trung tâm thông báo NOVIRA'; on='Bật'; off='Hoàn tác'; cancel='Hủy'
         info='Luôn hiện chuông cạnh đồng hồ, đếm thông báo và xếp tin mới lên đầu. Dùng Windows + A hoặc Windows + N. Chỉ áp dụng cho tài khoản hiện tại.'
         done_msg='Đã xử lý. Nếu cần, hãy đăng xuất rồi đăng nhập lại.'
         failed='Không thể cập nhật. Kiểm tra applet Thông báo của Cinnamon và phiên bản hệ thống.' ;;
    *) title='NOVIRA Notification Center'; on='Enable'; off='Undo'; cancel='Cancel'
       info='Keep the bell beside the clock, count notifications and list newest first. Use Super + A or Super + N. Current account only.'
       done_msg='Done. Sign out and back in if needed.'
       failed='Could not update. Check the Cinnamon Notifications applet and system version.' ;;
esac
if answer=$(zenity --question --title="$title" --text="$info" --width=390 --ok-label="$on" --cancel-label="$cancel" --extra-button="$off"); then
    option=--enable
elif [[ "$answer" == "$off" ]]; then
    option=--undo
else
    exit 0
fi
if /usr/bin/python3 -IB ./notifications.py "$option"; then
    zenity --info --title="$title" --text="$done_msg"
else
    zenity --error --title="$title" --text="$failed"
    exit 1
fi
