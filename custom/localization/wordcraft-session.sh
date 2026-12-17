# Sourced during X11 login. Xlib maps bare vi_VN to TCVN even on UTF-8 systems.
# Preserve explicit locale overrides and other desktop languages.
if [ "${XDG_SESSION_TYPE:-x11}" = x11 ] && [ "${LANG:-}" = vi_VN ] &&
   [ -z "${LC_ALL:-}" ] && [ -z "${LC_CTYPE:-}" ]; then
    export LANG=vi_VN.UTF-8
fi
