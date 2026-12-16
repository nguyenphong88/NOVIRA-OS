#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd -- "$(dirname -- "$0")"
case ${LANGUAGE:-${LANG:-en}} in
    vi*) title='NOVIRA Desktop · Preview 8'; on='Bật'; off='Hoàn tác'; cancel='Hủy'
         info='Bật trung tâm thông báo có tùy chọn âm lịch, tìm kiếm trên thanh tác vụ và thanh dung lượng ổ đĩa trong Máy tính. Chỉ áp dụng cho tài khoản hiện tại.'
         done_msg='Đã xử lý. Hãy lưu công việc, đăng xuất rồi đăng nhập lại để áp dụng đầy đủ.'
         failed='Không thể áp dụng. Kiểm tra phiên bản Preview 8, tiện ích Thông báo và các tệp đã sửa trong tài khoản.' ;;
    *) title='NOVIRA Desktop · Preview 8'; on='Enable'; off='Undo'; cancel='Cancel'
       info='Enable the notification center with optional lunar dates, taskbar search and drive usage in Computer. Current account only.'
       done_msg='Done. Save your work, then sign out and back in to apply all changes.'
       failed='Cannot apply. Check Preview 8, the Notifications applet and any locally modified extension files.' ;;
esac
if answer=$(zenity --question --title="$title" --text="$info" --width=410 --ok-label="$on" --cancel-label="$cancel" --extra-button="$off"); then
    option=--enable
elif [[ "$answer" == "$off" ]]; then
    option=--undo
else
    exit 0
fi
if /usr/bin/python3 -IB ./preview8_desktop.py "$option"; then
    zenity --info --title="$title" --text="$done_msg"
else
    zenity --error --title="$title" --text="$failed"
    exit 1
fi
