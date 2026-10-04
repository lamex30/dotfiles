#!/bin/sh
# date + time for the polybar clock module.
#
# This is a custom/script module on purpose: in this polybar build the
# internal/date module never emits click events (verified along the whole bar),
# so the calendar popup could not be opened by clicking the clock. Modules of
# type custom/script do fire click handlers - that is how the network and
# notification widgets work.
# Output mirrors the old internal/date format: %d.%m.%y  %I:%M %p
# NB: the formats must be quoted - "date +%I:%M %p" passes %p as a separate
# operand and date then errors out with "extra operand".
printf '%s  %s\n' "$(date "+%d.%m.%y")" "$(date "+%I:%M %p")"