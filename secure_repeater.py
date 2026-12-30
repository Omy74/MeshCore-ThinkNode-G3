#!/usr/bin/env python3
"""Patch only the selected repeater checkout; never the room server."""
from pathlib import Path
import argparse
import shutil
import re
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Expected exactly one occurrence of {old!r}; upstream changed")
    return text.replace(old, new, 1)


def mark_build(header):
    """Keep upstream release number, add c, and stamp this build in UTC."""
    today = datetime.now(timezone.utc)
    months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    build_date = f"{today.day} {months[today.month - 1]} {today.year}"
    assert len(build_date.encode("ascii")) <= 11
    version = r'(?m)^([ \t]*#define[ \t]+FIRMWARE_VERSION[ \t]+")([vV]?[0-9]+\.[0-9]+\.[0-9]+)c?("[ \t]*)$'
    header, count = re.subn(version, r'\g<1>\g<2>c\g<3>', header)
    if count != 1:
        raise RuntimeError("Unexpected upstream FIRMWARE_VERSION")
    date = r'(?m)^([ \t]*#define[ \t]+FIRMWARE_BUILD_DATE[ \t]+")[^"\n]+("[ \t]*)$'
    header, count = re.subn(date, lambda m: m[1] + build_date + m[2], header)
    if count != 1:
        raise RuntimeError("Unexpected upstream FIRMWARE_BUILD_DATE")
    return header


def apply(root, board):
    if board not in ("ThinkNode G3", "Heltec V3", "Heltec V4 OLED"):
        raise ValueError("Secure patch is repeater-only")
    example = root / "examples/simple_repeater"
    header = example / "MyMesh.h"
    source = example / "MyMesh.cpp"
    h = replace_once(header.read_text(), "  NodePrefs _prefs;\n",
                     "  NodePrefs _prefs;\n  bool _secure_mode = false;\n")
    h = mark_build(h)
    c = replace_once(source.read_text(), '#include "MyMesh.h"\n',
                     '#include "MyMesh.h"\n#include "SecureRepeaterPolicy.h"\n#include <Preferences.h>\n')
    c = replace_once(c, "  if (_prefs.disable_fwd) return false;\n",
                     "  if (_prefs.disable_fwd) return false;\n"
                     "  if (!secure_repeater::allowTransit(*packet, _secure_mode)) return false;\n")
    c = replace_once(c, "  _cli.loadPrefs(_fs);\n", """  _cli.loadPrefs(_fs);
  // Separate NVS setting: no changes to upstream NodePrefs layout.
  {
    Preferences securePrefs;
    if (securePrefs.begin("mc_secure", true)) {
      _secure_mode = securePrefs.getBool("enabled", false);
      securePrefs.end();
    }
  }
""")
    c = replace_once(c, "  // handle ACL related commands\n", """  // Same authenticated CLI entry point for serial, remote LoRa and G3 web.
  if (strcmp(command, "get secure") == 0) {
    strcpy(reply, _secure_mode ? "true" : "false");
    return;
  }
  if (strcmp(command, "set secure") == 0 || strncmp(command, "set secure ", 11) == 0) {
    bool enabled;
    if (strcmp(command, "set secure true") == 0) enabled = true;
    else if (strcmp(command, "set secure false") == 0) enabled = false;
    else {
      strcpy(reply, "Err - use set secure true/false");
      return;
    }
    Preferences securePrefs;
    if (!securePrefs.begin("mc_secure", false)) {
      strcpy(reply, "Err - secure settings unavailable");
      return;
    }
    const bool saved = securePrefs.putBool("enabled", enabled) == 1;
    securePrefs.end();
    if (!saved) {
      strcpy(reply, "Err - secure setting not saved");
      return;
    }
    _secure_mode = enabled;
    strcpy(reply, enabled ? "OK - secure true" : "OK - secure false");
    return;
  }

  // handle ACL related commands
""")
    web = root / "variants/thinknode_g3/G3Web.cpp"
    w = None
    if board in ("Heltec V3", "Heltec V4 OLED"):
        # Heltec repeater builds must never include the custom Wi-Fi/WebUI.
        variant = "heltec_v3" if board == "Heltec V3" else "heltec_v4"
        for f in ("G3Web.cpp", "G3Web.h"):
            if (root / "variants" / variant / f).exists():
                raise RuntimeError("Unexpected Heltec WebUI source")
    elif web.exists():
        w = replace_once(web.read_text(),
                         '<label>Potenza TX (dBm)</label>\n',
                         """<label>Filtro gruppi</label>
<div class="r"><button class="s" id="b_secure" onclick="secureMode()" disabled>Caricamento...</button></div>
<small>Secure Only: solo gruppi Secure; ADVERT, messaggi diretti e gestione LoRa restano attivi.</small>
<label>Potenza TX (dBm)</label>
""")
        w = replace_once(w, "let first=true;\nasync function refresh(){", """let SECURE=null,SECURE_BUSY=false;
function secureState(v){SECURE=v==='true'?true:v==='false'?false:null;const b=$('b_secure');b.disabled=SECURE===null||SECURE_BUSY;b.textContent=SECURE===null?'Stato non disponibile':SECURE?'Secure Only (passa a Normal)':'Normal (passa a Secure Only)'}
async function secureMode(){
  if(SECURE===null||SECURE_BUSY)return;
  const next=!SECURE;SECURE_BUSY=true;secureState(String(SECURE));
  try{
    const reply=await post('/api/cmd','c='+encodeURIComponent('set secure '+next));
    if(reply===null)return;
    $('out').textContent='> set secure '+next+'\\n'+reply;
    if(reply==='OK - secure '+next){secureState(String(next));msg(reply)}
    else msg(reply||'Impostazione non confermata',1);
  }catch(e){secureState('');msg('Stato non confermato',1)}
  finally{SECURE_BUSY=false;secureState(SECURE===null?'':String(SECURE));await refresh()}
}
let first=true;
async function refresh(){""")
        w = replace_once(w, "if(s.eth)rows.push", "if(!SECURE_BUSY)secureState(s.secure);\nrows.push(['Filtro gruppi',s.secure==='true'?'Secure Only':s.secure==='false'?'Normal':'non disponibile']);\nif(s.eth)rows.push")
        w = replace_once(w, '  field(o, "rep", "get repeat", 1);\n',
                         '  field(o, "rep", "get repeat", 1);\n  field(o, "secure", "get secure", 1);\n')
    else:
        w = None
    # Write only after every replacement was checked.
    header.write_text(h)
    source.write_text(c)
    shutil.copyfile(HERE / "SecureRepeaterPolicy.h", example / "SecureRepeaterPolicy.h")
    if w is not None:
        web.write_text(w)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--board", required=True, choices=["ThinkNode G3", "Heltec V3", "Heltec V4 OLED"])
    args = parser.parse_args()
    apply(args.root, args.board)
