#!/bin/bash
# MARKETING CAPTURE (not a test): saves clean screenshots and screen recordings of ShowFee for the social media campaign.
# Runs when .github/uitest/QUICK exists on the "marketing" branch. Nothing here is released.
source <(sed -n '1,45p' .github/uitest/full.sh)
rec() { adb shell rm -f /sdcard/$1.mp4; (adb shell screenrecord --bit-rate 12000000 /sdcard/$1.mp4 &) ; sleep 2; RECN=$1; }
stop() { sleep 2; adb shell pkill -INT screenrecord; sleep 3; adb pull /sdcard/$RECN.mp4 $OUT/$RECN.mp4 > /dev/null 2>&1 && echo "saved $RECN" >> $R || echo "MISSING $RECN" >> $R; }
slow() { sleep ${1:-1.2}; }
# The emulator's own launcher sometimes shows "isn't responding": tap Wait so it never covers the app
nodialog() { for i in 1 2 3; do if $UI has "isn't responding" > /dev/null; then $UI tap "=Wait" > /dev/null; sleep 1.5; else return; fi; done; }
eval "$(declare -f shot | sed '1s/shot/shot_raw/')"; shot() { nodialog; shot_raw "$@"; }
eval "$(declare -f rec | sed '1s/rec/rec_raw/')"; rec() { nodialog; rec_raw "$@"; }
sleep 20; nodialog
# Clean status bar: 09:30, full battery and signal, no notification icons
adb shell settings put global sysui_demo_allowed 1
demo() { adb shell am broadcast -a com.android.systemui.demo -e command "$@" > /dev/null; }
demo enter; demo clock -e hhmm 0930; demo battery -e level 100 -e plugged false; demo network -e wifi show -e level 4 -e fully true
demo network -e mobile show -e datatype none -e level 4 -e fully true; demo notifications -e visible false
seeder --es task seed
seeder --es task plan --es plan -

section "Screens"
main --es page gigs --es gigsTab unpaid; shot "mk-home-unpaid"
main --es page gigs --es gigsTab all; shot "mk-home-all"
main --es page calendar; shot "mk-calendar"
main --es page clients; shot "mk-clients"
main --es page money; shot "mk-money"
gig 4; shot "mk-booking-4"
gig 3; shot "mk-booking-3"

section "Recording: add a booking"
main --es page gigs --es gigsTab all
rec rec-add-booking
$UI tap "Add a booking" > /dev/null; slow
$UI fill "Client (who pays you)" "Sarah Vella" > /dev/null; slow .6
$UI fill "Client email" "sarah.vella@gmail.com" > /dev/null; slow .6
$UI fill "Event / venue" "Wedding reception, Villa Arrigo" > /dev/null; slow .6
$UI tapafter "Booking date" > /dev/null; slow; $UI tap "=OK" > /dev/null; slow .6
$UI tapafter "Start time" > /dev/null; slow; $UI tap "=OK" > /dev/null; slow .6
$UI fill "Fee (" "450" 2 > /dev/null; slow .6
$UI tap "=SAVE" 2 > /dev/null; slow 2
if $UI has "Add to your calendar?" > /dev/null; then $UI tap "=NOT NOW" > /dev/null; slow; fi
$UI has "Sarah Vella" 4 > /dev/null; slow 2
stop
dcheck "New booking saved" "Sarah Vella"
gig 11; shot "mk-booking-new"
seeder --es task invoice --el id 11
adb pull "/sdcard/Android/data/$PKG/files/invoice-11.pdf" $OUT/mk-invoice.pdf > /dev/null 2>&1 && ok "Invoice made" || bad "Invoice made"

section "Recording: paid in full"
gig 3
rec rec-paid
slow 1.5; nodialog; $UI tap "Paid in full" -4 > /dev/null; slow 2.5
main --es page gigs --es gigsTab unpaid; slow 2.5
stop
check "Paid in full worked" "Fully paid" 0 || true

section "Recording: extras and VAT"
rec rec-extras
source <(sed -n '2,17p' .github/uitest/extras.sh)
slow 2
stop
gig 4; shot "mk-booking-extras"
seeder --es task invoice --el id 4
adb pull "/sdcard/Android/data/$PKG/files/invoice-4.pdf" $OUT/mk-invoice-vat.pdf > /dev/null 2>&1 && ok "VAT invoice made" || bad "VAT invoice made"

section "Recording: booking request"
source <(sed -n '1,74p' .github/uitest/booking.sh)
adb shell cmd statusbar expand-notifications; sleep 2; shot "mk-notification"; adb shell cmd statusbar collapse
main --es page gigs; sleep 6; main --es page gigs
rec rec-request
slow 1.5; $UI tap "new booking requests" > /dev/null; sleep 4
$UI tap "Paul Grech" > /dev/null; slow 2.5
$UI tap "=Accept" 2 > /dev/null; slow 1.5
$UI fill "Fee (" "200" 2 > /dev/null; slow 1
$UI tap "=SAVE" > /dev/null; sleep 4
if $UI has "Add to your calendar?" > /dev/null; then $UI tap "=NOT NOW" > /dev/null; sleep 2; fi
slow 2
stop
shot "mk-request-accepted"

section "Recording: calendar sync"
rec rec-calsync
source <(sed -n '1,12p' .github/uitest/calsync.sh | sed 's/Test calendar/Maria Borg/g')
main --es page calendar; slow 2.5
stop
settings; $UI tap "Calendar sync" 4 > /dev/null; sleep 2; shot "mk-calsync-on"

section "Done"
nocrash "Whole run"
echo "" >> $R; echo "TOTAL: $pass passed, $fail failed" | tee -a $R
exit 0
