# Miri · Moving alarm-clock body

This replaces the pocket design. The Windows build is the software test rig. The first physical milestone is a rolling base that stops reliably on a contained floor course. A free-moving desk robot needs independent edge protection and a physical perimeter before unattended use can even be considered.

## Size and character

Start with a 170 mm round front, approximately 145 mm deep and 185 mm tall including the wheels. Print a cardboard silhouette first. The display sits in a deep charcoal bezel with a cream surround and two apricot cheek caps. Petting pads sit under the crown. The face should tilt up about 10° toward a seated person. A soft rubber bumper follows the lower perimeter. Keep the lowest 45–55 mm of the shell for drive hardware and a low center of mass. These are packaging targets. Check board dimensions, cable bends, cooling, balance and full steering clearance before printing.

Use two rubber wheels under the body. She can roll over to a chosen spot, rotate to face you and do a short celebratory turn. Her face should still animate while she is parked. Skip a powered neck initially. A camera, face recognition and automatic following are unnecessary for the first release.

## Parts to prototype in stages

| Stage | Candidate | Quantity and purpose |
|---|---|---|
| Face | [Waveshare 4-inch round HDMI touch panel, SKU 27486](https://www.waveshare.com/4inch-720x720-lcd.htm) | One 720 × 720 display. Test over HDMI and USB on the current computer before choosing an internal host. |
| Brain | [Raspberry Pi 5](https://www.raspberrypi.com/news/heating-and-cooling-raspberry-pi-5/) with 8 GB or more and active cooling, or a compact x86 PC | One evaluation host. Measure response time on borrowed hardware first. The desktop build is Windows-specific. Linux needs matching inference binaries, local voice output and a new launcher. An x86 Windows board is the lower software migration risk. |
| Touch and drive | RP2040 or ESP32-S3 development board | One dedicated microcontroller. Keep the control loop independent of inference. Use wired USB serial. Disable wireless features. |
| Motor pair | [Pololu 100:1 LP 6 V gearmotor with 12 CPR encoder, item 5113](https://www.pololu.com/product/5113/specs) | Two with cables, suitable brackets and 3 mm D-shaft hubs. Rated no-load speed 130 rpm. Verify torque with a weighted dummy shell before buying the final set. |
| Drive | [DRV8833 dual driver carrier](https://www.pololu.com/product/2130) | One for both motors. Validate supply, fault logic, thermal limits and current measurements on the bench. |
| Rolling hardware | 42 mm diameter rubber tires, low-friction ball support and guarded wheel openings | Two powered wheels, one support. Start with 110 mm wheel center spacing. Check tipping over transitions on the intended surface. |
| Crown | [CAP1188 breakout](https://learn.adafruit.com/adafruit-cap1188-breakout/wiring) | Three copper zones in a row, two cheek contacts, spare inputs. Bond internally behind a removable thin nonconductive panel. |
| Edge sensing | Four downward reflectance sensor modules plus independent front and rear surface checks | Test over the full range of desk materials. Dark, glossy and transparent surfaces can defeat sensing. A sensor fault must inhibit motion. |
| Obstacles | Bumper switches and forward ranging, for example [VL53L1X](https://www.st.com/content/ccc/resource/technical/document/datasheet/group3/7d/85/c8/95/fb/3b/4e/2d/DM00452094/files/DM00452094.pdf/jcr%3Acontent/translations/en.DM00452094.pdf) | Check minimum distance and field of view. Mount for obstacle sensing. Its 4 cm minimum guaranteed range makes it unsuitable for a 1 cm downward gap. |
| Audio | Compact USB microphone with physical mute and a separately powered speaker | Test fan noise and motor interference. Stop motion for voice capture in the first build. |
| Power | Vendor-rated bench supplies first, later a professionally assembled protected pack and matched regulators | Provide independent motor supply cutoff, supply monitoring and an accessible stop switch. Keep charging and drive interlocked. Do not select battery capacity before measuring the whole unit. |

## Engineering handoff

The app currently integrates simulated wheel speeds at a nominal 110 mm track, limits wheel speed to 2–12 cm/s and starts at 8 cm/s. The map is a test fixture. The shaded rectangle is the allowed center region on a simulated 90 × 56 cm desk. The 11 cm border is only a simulator assumption. Physical stopping distance, footprint, localization error and sensor geometry determine the hardware limit.

With 42 mm wheels and 80 mm/s requested travel, the wheel speed target is approximately 36.4 rpm. At 120 mm/s it is 54.6 rpm. Use measured encoder counts over ten wheel revolutions to calibrate distance per count. Gear ratio tolerances, tire slip and friction make open-loop timing inaccurate.

Proposed hardware split

    Host app → bounded movement request → microcontroller → driver → wheels
    Host app ← position and fault messages ← encoders, bumpers and edge sensors
    Host app ← contact zone events ← capacitive crown
    Host app → display-only renderer and local speaker

Use millimetres and milliseconds in serial messages. Keep a version, sequence number, left and right velocity request, short expiry, integrity check and a separate stop command. The controller starts disarmed and accepts motion only in a locally enabled test session. Stale commands must expire without an app callback. Clamp velocities on the controller. A motor cutoff independent of the host must remain available. Never pass generated language model text directly to a motor controller.

## Test gates

1. **Monitor only.** Use today's Windows build for a week. Log latency and your reaction to 20 stories without storing private transcripts. Decide if the voice and style feel right.
2. **Face on a stand.** Click Face only for a square 720 × 720 canvas with circular artwork. Double-click or press Escape to return. Test the 4-inch circle at desk distance. This mode uses the same browser tab. A separate private maintenance display is still needed to use chat and the hardware face simultaneously.
3. **Wheels lifted.** Verify encoder sign, stop switch, command expiry, sensor health, unplugged cable, host crash and low voltage with wheels suspended. Verify no unexpected start after reboot.
4. **Contained floor course.** Start at 2 cm/s. Use foam barriers, dummy mass and no exposed drop. Test forward, reverse and pivot. Measure worst-case stopping distance including sensing delay. Check that petting, lifting, speech capture and cable connection inhibit motion.
5. **Protected tabletop.** Fit a rigid continuous perimeter and start with the same slow speed. Test the actual surface in daylight and darkness. Keep people, pets, liquids and cables out of the area. Treat the robot as supervised. No open desk edge trials.
6. **Portability.** Measure wall and battery-side draw during idle, voice inference, movement and peak combined use. For an illustrative 12 W average and three hours, 36 Wh must reach loads. At 80% delivery that suggests 45 Wh stored before additional design reserve. Validate with the actual electronics and the pack manufacturer. Provide ventilation and service access.

The simulator has no real motor output, serial transport, physical sensors or localization. Explore uses direct travel toward random safe points and stops when obstructed. It does not route around obstacles. Physical roaming, voice quality in a noisy room, weight and runtime remain unverified.
