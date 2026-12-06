[app]

title = Apex Creator
package.name = apexcreator
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 0.1
requirements = python3,kivy,faker

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.build_tools = 33.0.2

[buildozer]

log_level = 2
warn_on_root = 1
