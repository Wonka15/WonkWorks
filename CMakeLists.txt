# 🟢 HOW IT WORKS: tells GitHub how to turn the C files into WonkWorks.vpk, and which pictures and sounds go inside.
# 🟣 BEGINNER TIP: for a new version, raise WS_FILE_VERSION and WS_SFO_VERSION below. Both must go up together.
# 🔴 DEBUG: a new .c file only counts after you add it to the list under add_executable.
cmake_minimum_required(VERSION 3.14)

if(NOT DEFINED ENV{VITASDK})
  message(FATAL_ERROR "VITASDK not set")
endif()

set(CMAKE_TOOLCHAIN_FILE "$ENV{VITASDK}/share/vita.toolchain.cmake" CACHE PATH "Vita toolchain")
project(WonkWorks C)
include("$ENV{VITASDK}/share/vita.cmake" REQUIRED)

set(CMAKE_C_STANDARD 99)
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -O2 -Wall -Wno-format-truncation")

# 🟣 BEGINNER TIP: for a new release raise both versions, then push a tag such as v1.0.1. The store updates itself.
set(WS_TITLEID "WNKI00001")
set(WS_UPDATER_TITLEID "WNKI00002")
set(WS_SFO_VERSION "01.21")
set(WS_FILE_VERSION "1.2.1")
set(WS_VPK_NAME "WonkWorks.vpk")
set(WS_DISPLAY_NAME "WonkWorks")
set(WS_ARTIFACTS_DIR "${CMAKE_SOURCE_DIR}/artifacts/current")

# The original store can also use private beta, report and background services on WolffsRoom's own servers.
# WonkWorks doesn't use any of them.
set(WS_MAIN_RELEASE OFF)
set(WS_BACKGROUND_TEST OFF)
set(WS_BACKGROUND_DATA OFF)
set(WS_BETA_TEST OFF)
set(WS_R2_TEST OFF)

# Puts any file inside the program itself (ld -b binary). It can then be read through the names
# _binary_<path>_start and _end. VitaSeed and VitaShell do the same.
function(add_resources out_var)
  set(result)
  foreach(ref_f ${ARGN})
    set(out_f "${CMAKE_CURRENT_BINARY_DIR}/${ref_f}.o")
    get_filename_component(out_dir ${out_f} DIRECTORY)
    add_custom_command(OUTPUT ${out_f}
      COMMAND ${CMAKE_COMMAND} -E make_directory ${out_dir}
      COMMAND ${CMAKE_LINKER} -r -b binary -o ${out_f} ${ref_f}
      DEPENDS ${ref_f}
      WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
      COMMENT "Embutindo ${ref_f}"
      VERBATIM)
    list(APPEND result ${out_f})
  endforeach()
  set(${out_var} "${result}" PARENT_SCOPE)
endfunction()

add_resources(ws_res resources/head.bin)

# ------------------------------------------------------------------ app principal

add_executable(${PROJECT_NAME}
  ${ws_res}
  src/main.c
  src/gfx.c
  src/opening.c
  src/glass.c
  src/audio.c
  src/catalog.c
  src/qr.c
  src/image_queue.c
  src/store.c
  src/sync.c
  src/jobs.c
  src/background_data.c
  src/re4_install.c
  src/net.c
  src/polls.c
  src/install.c
  src/touch_plugin.c
  src/fsutil.c
  src/registry.c
  src/json.c
  src/video.c
  src/vendor/sha1.c
  # 🔴 DEBUG: jobs.c uses a path helper from these two, so they stay in every build
  src/vendor/liveareaplus/data_job.c
  src/vendor/liveareaplus/data_queue_io.c
)

target_include_directories(${PROJECT_NAME} PRIVATE src src/vendor)
target_compile_definitions(${PROJECT_NAME} PRIVATE WS_MAIN_RELEASE=$<BOOL:${WS_MAIN_RELEASE}> WS_VERSION="${WS_FILE_VERSION}")
if(WS_BACKGROUND_DATA)
  if(LP_SERVICE_BINARY)
    target_sources(${PROJECT_NAME} PRIVATE "${LP_SERVICE_SOURCE}/client/service_client.c" "${LP_SERVICE_SOURCE}/client/vdb_guard.c" "${LP_SERVICE_SOURCE}/client/vdb_guard_vita.c" "${LP_SERVICE_SOURCE}/client/compat/tai_document.c" "${LP_SERVICE_SOURCE}/client/compat/tai_file_io.c")
    target_include_directories(${PROJECT_NAME} PRIVATE "${LP_SERVICE_SOURCE}/include")
    target_compile_definitions(${PROJECT_NAME} PRIVATE WS_UNIFIED_SERVICE=1)
    target_link_libraries(${PROJECT_NAME} SceRtc_stub ScePower_stub)
  else()
    add_subdirectory(resident)
  endif()
  target_compile_definitions(${PROJECT_NAME} PRIVATE WS_BACKGROUND_DATA=1 WS_BG_OWNER="${WS_TITLEID}")
  target_link_libraries(${PROJECT_NAME} taihen_stub)
  if(LP_SERVICE_BINARY)
    set(ws_background_files "${LP_SERVICE_BINARY}" module/livearea-service.suprx)
  else()
  set(ws_background_files "${CMAKE_CURRENT_BINARY_DIR}/resident/wolffs-download-service.suprx" module/wolffs-download-service.suprx)
  endif()
endif()
if(WS_BETA_TEST)
  target_sources(${PROJECT_NAME} PRIVATE src/beta.c src/media_install.c src/nothuman_public.c)
  target_compile_definitions(${PROJECT_NAME} PRIVATE WS_BETA_TEST=1)
endif()
if(WS_R2_TEST)
  target_compile_definitions(${PROJECT_NAME} PRIVATE WS_R2_TEST=1)
endif()
if(WS_BACKGROUND_TEST)
  target_compile_definitions(${PROJECT_NAME} PRIVATE WS_BACKGROUND_TEST=1 WS_DATA="ux0:data/WolffsStoreBgTest")
endif()
# The same network and zip libraries as VitaSeed (curl + OpenSSL + libarchive).
target_link_libraries(${PROJECT_NAME}
  vita2d
  freetype
  png
  jpeg
  webpdecoder
  curl
  zip
  archive
  zstd
  lzma
  expat
  bz2
  z
  ssl
  crypto
  pthread
  SceGxm_stub
  SceDisplay_stub
  SceCommonDialog_stub
  SceSysmodule_stub
  SceCtrl_stub
  SceTouch_stub
  SceIme_stub
  SceAudio_stub
  SceAvPlayer_stub
  SceAppMgr_stub
  SceAppUtil_stub
  SceIofilemgr_stub
  SceNet_stub
  SceNetCtl_stub
  SceRtc_stub
  SceShellSvc_stub
  ScePromoterUtil_stub
  SceSysmem_stub
  SceKernelThreadMgr_stub
  SceKernelModulemgr_stub
  SceProcessmgr_stub
  SceLibKernel_stub
  m
  mathneon
  c
)

# UNSAFE: installing VPKs needs extended permissions, like VitaShell and VitaSeed.
vita_create_self(eboot.bin ${PROJECT_NAME} UNSAFE)

# ------------------------------------------------------------------ updater (WNKI00002)

add_executable(WonkWorksUpdater updater/main.c)
target_link_libraries(WonkWorksUpdater
  vita2d
  SceGxm_stub
  SceDisplay_stub
  SceCommonDialog_stub
  SceSysmodule_stub
  SceAppMgr_stub
  ScePromoterUtil_stub
  SceKernelThreadMgr_stub
  SceProcessmgr_stub
  SceLibKernel_stub
  m
  c
)
vita_create_self(updater_eboot.bin WonkWorksUpdater UNSAFE)

# Versioned helper SFO: stale unversioned outputs can survive incremental
# builds, leaving SceShell's APP_VER/LiveArea cache unchanged.
set(WS_UPDATER_SFO ${CMAKE_CURRENT_BINARY_DIR}/updater_param_${WS_SFO_VERSION}.sfo)
add_custom_command(OUTPUT ${WS_UPDATER_SFO}
  COMMAND vita-mksfoex -s TITLE_ID=${WS_UPDATER_TITLEID} -s APP_VER=${WS_SFO_VERSION}
          "WonkWorks Updater" ${WS_UPDATER_SFO}
  DEPENDS ${CMAKE_SOURCE_DIR}/CMakeLists.txt
  VERBATIM)
add_custom_target(ws_updater_sfo ALL DEPENDS ${WS_UPDATER_SFO})

# ------------------------------------------------------------------ VPK

# The text catalog makes sure there is something to see without internet, and data/tex holds the
# pictures of the app itself. Covers and screenshots are not in the VPK:
# the first sync downloads them to the memory card.
file(GLOB_RECURSE ws_data RELATIVE ${CMAKE_SOURCE_DIR}
  ${CMAKE_SOURCE_DIR}/data/certs/cacert.pem
  ${CMAKE_SOURCE_DIR}/data/tex/*
  ${CMAKE_SOURCE_DIR}/data/download-icons/*.png
  ${CMAKE_SOURCE_DIR}/data/catalog.txt
  ${CMAKE_SOURCE_DIR}/data/music/parade.pcm
  ${CMAKE_SOURCE_DIR}/data/music/garage.pcm
  ${CMAKE_SOURCE_DIR}/data/music/bossa.pcm
  ${CMAKE_SOURCE_DIR}/data/music/sunset.pcm
  ${CMAKE_SOURCE_DIR}/data/music/cloud.pcm)
set(ws_files)
if(WS_R2_TEST)
  list(APPEND ws_files "${CMAKE_SOURCE_DIR}/data/certs/r2-ca.pem" data/certs/r2-ca.pem)
endif()
foreach(f ${ws_data})
  list(APPEND ws_files ${CMAKE_SOURCE_DIR}/${f} ${f})
endforeach()

vita_create_vpk(${WS_VPK_NAME} ${WS_TITLEID} eboot.bin
  VERSION ${WS_SFO_VERSION}
  NAME "${WS_DISPLAY_NAME}"
  FILE
    # Native poll vote insertion sprites (cropped, small RGBA PNGs).
    ${CMAKE_SOURCE_DIR}/assets/polls/caixa.png data/polls/caixa.png
    ${CMAKE_SOURCE_DIR}/assets/polls/papel.png data/polls/papel.png
    ${CMAKE_SOURCE_DIR}/assets/livearea/icon0.png sce_sys/icon0.png
    ${CMAKE_SOURCE_DIR}/assets/livearea/bg0.png sce_sys/livearea/contents/bg0.png
    ${CMAKE_SOURCE_DIR}/assets/livearea/startup.png sce_sys/livearea/contents/startup.png
    ${CMAKE_SOURCE_DIR}/assets/livearea/template.xml sce_sys/livearea/contents/template.xml
    # WNKI00001 installs only the updater_v2/ helper with ID WNKI00002.
    ${CMAKE_CURRENT_BINARY_DIR}/updater_eboot.bin updater_v2/eboot.bin
    ${WS_UPDATER_SFO} updater_v2/sce_sys/param.sfo
    ${CMAKE_SOURCE_DIR}/assets/livearea_autoupdater/icon0.png updater_v2/sce_sys/icon0.png
    ${CMAKE_SOURCE_DIR}/assets/livearea_autoupdater/bg0.png updater_v2/sce_sys/livearea/contents/bg0.png
    ${CMAKE_SOURCE_DIR}/assets/livearea_autoupdater/startup.png updater_v2/sce_sys/livearea/contents/startup.png
    ${CMAKE_SOURCE_DIR}/assets/livearea_autoupdater/template.xml updater_v2/sce_sys/livearea/contents/template.xml
    ${CMAKE_SOURCE_DIR}/data/tex/paw4.wrt updater_v2/data/tex/paw4.wrt
    # 🔴 DEBUG: version 1.0.0 refuses to update itself if this old font is missing. Keep it.
    ${CMAKE_SOURCE_DIR}/data/tex/font_title.wrt updater_v2/data/tex/font_title.wrt
    ${CMAKE_SOURCE_DIR}/data/tex/wallpaper.wrt updater_v2/data/tex/wallpaper.wrt
    ${CMAKE_SOURCE_DIR}/data/tex/font_t2.wrt updater_v2/data/tex/font_t2.wrt
    ${CMAKE_SOURCE_DIR}/data/tex/font_t2.wid updater_v2/data/tex/font_t2.wid
    ${CMAKE_SOURCE_DIR}/data/tex/font_t4.wrt updater_v2/data/tex/font_t4.wrt
    ${CMAKE_SOURCE_DIR}/data/tex/font_t4.wid updater_v2/data/tex/font_t4.wid
    ${ws_background_files}
    ${ws_files}
)
add_dependencies(${WS_VPK_NAME}-vpk updater_eboot.bin-self ws_updater_sfo)
if(WS_BACKGROUND_DATA AND NOT LP_SERVICE_BINARY)
  add_dependencies(${WS_VPK_NAME}-vpk wolffs-download-service.suprx-self)
endif()

add_custom_target(ws_copy_artifact ALL
  COMMAND ${CMAKE_COMMAND} -E make_directory ${WS_ARTIFACTS_DIR}
  COMMAND ${CMAKE_COMMAND} -E copy ${CMAKE_CURRENT_BINARY_DIR}/${WS_VPK_NAME} ${WS_ARTIFACTS_DIR}/${WS_VPK_NAME}
  DEPENDS ${CMAKE_CURRENT_BINARY_DIR}/${WS_VPK_NAME}
  COMMENT "Copiando ${WS_VPK_NAME} para artifacts/current"
)
