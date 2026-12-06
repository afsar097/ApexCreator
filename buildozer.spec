[app]

# (str) Title of your application
title = Apex Creator Browser

# (str) Package name
package.name = apexcreator

# (str) Package domain (needed for android/ios packaging)
package.domain = org.example.apexcreator

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,jpeg,kv,atlas,txt

# (list) List of inclusions using pattern matching
source.include_patterns = assets/*

# (list) Source files to exclude (let empty to not exclude anything)
source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = tests, bin, venv

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
# (comma separated e.g. requirements = sqlite3,kivy)
requirements = python3,kivy,faker

# (str) Presplash of the application
presplash.filename = %(source.dir)s/assets/logo.png

# (str) Icon of the application
icon.filename = %(source.dir)s/assets/logo.png

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (list) The Android architectures to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a, armeabi-v7a

# (bool) Indicate whether the screen should stay awake
fullscreen = 0

# (str) Presplash background color (for android)
android.presplash_color = #0D0915

# (bool) Indicate if your application should be packaged using Android App Bundle (AAB)
android.release_artifact = apk
android.debug_artifact = apk

# (bool) Use --private data storage approved for Android API level 20+
android.private_storage = True

# (bool) If True, then skip trying to update the Android SDK
android.skip_update = True

# (bool) If True, then automatically accept SDK license agreements
android.accept_sdk_license = True


[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
