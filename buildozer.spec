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
source.include_exts = py,png,jpg,jpeg,kv,atlas

# (list) List of inclusions using pattern matching
source.include_patterns = assets/*

# (str) Application versioning (method 1)
version = 1.0

# (str) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,pyjnius

# (str) Presplash of the application
presplash.filename = %(source.dir)s/assets/logo.png

# (str) Icon of the application
icon.filename = %(source.dir)s/assets/logo.png

# (list) Supported orientations
# Valid options are: landscape, portrait, portrait-reverse or landscape-reverse
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (string) Presplash background color (for android presplash)
# Supported formats are #RRGGBB #AARRGGBB or one of the following names:
# red, blue, green, black, white, gray, cyan, magenta, yellow, lightgray,
# darkgray, grey, lightgrey, darkgrey, aqua, fuchsia, lime, maroon, navy,
# olive, purple, silver, teal.
android.presplash_color = #0A0514

# (string) Indicate whether the screen should stay awake
android.wakelock = True

# (list) Permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 33

# (str) Android NDK version to use
android.ndk = 25b

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Android Activity
# use that parameter only if you have your own custom class
#android.activity_class_name = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Python Service
#android.service_class_name = org.kivy.android.PythonService

# (str) Android additional libraries to copy into libs/armeabi
#android.add_libs_armeabi = libs/android/*.so
#android.add_libs_armeabi_v7a = libs/android-v7a/*.so
#android.add_libs_arm64_v8a = libs/android-v8a/*.so
#android.add_libs_x86 = libs/x86/*.so
#android.add_libs_mips = libs/mips/*.so

# (bool) Indicate whether the project should be auto-backed up
android.allow_backup = True

# (str) The format used to package the app for release mode (aab or apk or aar).
android.release_artifact = apk

# (str) The format used to package the app for debug mode (aab or apk or aar).
android.debug_artifact = apk

# (str) python-for-android branch to use, defaults to master
p4a.branch = master

# (list) The Android archs to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.backup_enabled = True

# (str) Path to a custom keystore
#android.keystore =

# (str) Keystore alias name
#android.keyalias =

# (bool) Skip button forcing upward scroll when soft keyboard appears
android.skip_update_check = False

# (bool) If True, then automatic SDK license acceptance will be tried.
android.accept_sdk_license = True

# (str) Android logcat filters to use
android.logcat_filters = *:S python:D

# (bool) Copy library instead of making a link to it
android.copy_libs = 1

# (str) The Android archs to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# (already set above to arm64-v8a)

# (int) overrides Android presplash screen duration (seconds)
#android.presplash_duration = 3

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

# (str) Path to build artifact storage, relative to this directory
bin_dir = ./bin

# (str) Directory to build into (leave empty to use default)
#build_dir = ./.buildozer
