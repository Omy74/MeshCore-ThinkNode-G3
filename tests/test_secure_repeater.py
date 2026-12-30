#!/usr/bin/env python3
"""Host test with the real upstream Packet declaration and a fake ESP32 NVS.
Run from the patched MeshCore checkout, or pass its root as argv[1].
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import re
from datetime import datetime, timezone, timedelta

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
example = root / "examples/simple_repeater"
source = (example / "MyMesh.cpp").read_text()
header = (example / "MyMesh.h").read_text()
assert re.search(r'(?m)^\s*#define\s+FIRMWARE_VERSION\s+"[vV]?[0-9]+\.[0-9]+\.[0-9]+c"\s*$', header)
today = datetime.now(timezone.utc)
months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
valid_dates = {f"{d.day} {months[d.month - 1]} {d.year}"
               for d in (today, today - timedelta(days=1))}
date = re.search(r'(?m)^\s*#define\s+FIRMWARE_BUILD_DATE\s+"([^"]+)"\s*$', header)
assert date and date[1] in valid_dates and len(date[1].encode("ascii")) <= 11
load_start = source.index("  // Separate NVS setting:")
load_end = source.index("  acl.load(", load_start)
cli_start = source.index("  // Same authenticated CLI entry point")
cli_end = source.index("  // handle ACL related commands", cli_start)
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    shutil.copyfile(root / "src/Packet.h", d / "Packet.h")
    shutil.copyfile(example / "SecureRepeaterPolicy.h", d / "SecureRepeaterPolicy.h")
    (d / "MeshCore.h").write_text("""
#pragma once
#include <stdint.h>
#include <stddef.h>
#define MAX_PATH_SIZE 64
#define MAX_PACKET_PAYLOAD 184
""")
    (d / "test.cpp").write_text(r'''
#include <cassert>
#include <initializer_list>
#include <cstring>
#include <cstdio>
#include "SecureRepeaterPolicy.h"
mesh::Packet::Packet() : header(0), payload_len(0), path_len(0), payload{} {}
struct Preferences {
  static bool exists, value, failOpen, failWrite;
  bool begin(const char* ns, bool readOnly) {
    assert(!strcmp(ns, "mc_secure"));
    return !failOpen && (!readOnly || exists);
  }
  bool getBool(const char* key, bool fallback) {
    assert(!strcmp(key, "enabled"));
    return exists ? value : fallback;
  }
  size_t putBool(const char* key, bool v) {
    assert(!strcmp(key, "enabled"));
    if (failWrite) return 0;
    exists=true; value=v; return 1;
  }
  void end() {}
};
bool Preferences::exists=false, Preferences::value=false,
     Preferences::failOpen=false, Preferences::failWrite=false;
struct Repeater {
  bool _secure_mode=false;
  void load() {
''' + source[load_start:load_end] + r'''
  }
  void cli(const char* command, char* reply) {
''' + source[cli_start:cli_end] + r'''
    strcpy(reply, "upstream");
  }
};
int main() {
  using secure_repeater::allowTransit;
  mesh::Packet p;
  unsigned cases=0;
  // Actual wire encoder accepts n=1..154, with padding near legacy lengths.
  bool expectedWire[256][256]={};
  for (unsigned n=1; n<=154; ++n) {
    unsigned pad=(n+27)%16==0;
    if (n+pad<=154) expectedWire[n+pad+30][pad?0x81:1]=true;
  }
  for (int type : {PAYLOAD_TYPE_GRP_TXT, PAYLOAD_TYPE_GRP_DATA}) {
    for (unsigned route=0; route<4; ++route) {
      for (unsigned ver=0; ver<4; ++ver) {
        p.header=(type<<PH_TYPE_SHIFT)|(ver<<PH_VER_SHIFT)|route;
        for (unsigned len=0; len<256; ++len) {
          p.payload_len=len;
          for (unsigned flag=0; flag<256; ++flag) {
            p.payload[1]=flag;
            bool expected=ver==PAYLOAD_VER_1 && expectedWire[len][flag];
            assert(allowTransit(p,true)==expected);
            assert(allowTransit(p,false));
            ++cases;
          }
        }
      }
    }
  }
  for (int type=0; type<16; ++type) {
    p.header=type<<PH_TYPE_SHIFT; p.payload_len=0;
    assert(allowTransit(p,false));
    assert(allowTransit(p,true)==(type<=PAYLOAD_TYPE_CONTROL &&
           type!=PAYLOAD_TYPE_GRP_TXT && type!=PAYLOAD_TYPE_GRP_DATA &&
           type!=PAYLOAD_TYPE_MULTIPART));
  }
  char reply[100]; Repeater a; a.load();
  a.cli("get secure",reply); assert(!strcmp(reply,"false"));
  a.cli("set secure true",reply); assert(!strcmp(reply,"OK - secure true"));
  Repeater b; b.load(); b.cli("get secure",reply); assert(!strcmp(reply,"true"));
  b.cli("set secure typo",reply); assert(!strncmp(reply,"Err",3) && b._secure_mode);
  Preferences::failWrite=true;
  b.cli("set secure false",reply); assert(!strncmp(reply,"Err",3) && b._secure_mode);
  Preferences::failWrite=false; Preferences::failOpen=true;
  b.cli("set secure false",reply); assert(!strncmp(reply,"Err",3) && b._secure_mode);
  Preferences::failOpen=false;
  b.cli("set secure false",reply); assert(!strcmp(reply,"OK - secure false"));
  Repeater c; c.load(); assert(!c._secure_mode);
  c.cli("set repeat off",reply); assert(!strcmp(reply,"upstream"));
  printf("%u framing cases, all packet classes and CLI/NVS tests passed\n",cases);
}
'''.replace('#include <cassert>', '#include <cassert>\n#include <initializer_list>'))
    subprocess.run(["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-Werror",
                    "-I", str(d), str(d/"test.cpp"), "-o", str(d/"test")], check=True)
    subprocess.run([str(d/"test")], check=True)
