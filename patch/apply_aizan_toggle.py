#!/usr/bin/env python3
import os, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "."
SHARED = os.path.join(REPO, "TMessagesProj/src/main/java/org/telegram/messenger/SharedConfig.java")
JAVA = os.path.join(REPO, "TMessagesProj/src/main/java/org/telegram/messenger/voip/CallAudioDevice.java")
CXX = os.path.join(REPO, "TMessagesProj/jni/voip/org_telegram_messenger_voip_Instance.cpp")
TGC_H = os.path.join(REPO, "tgcalls/group/GroupAudioCapturePostProcessor.h")
TGC_C = os.path.join(REPO, "tgcalls/group/GroupAudioCapturePostProcessor.cpp")

def patch_once(path, anchor, add_text, marker):
with open(path, encoding="utf-8") as f:
    s = f.read()
if marker in s:
    print(f"[skip] {path}")
    return
if s.count(anchor) != 1:
    sys.exit(f"[fail] anchor mismatch in {path}")
with open(path, "w", encoding="utf-8") as f:
    f.write(s.replace(anchor, add_text, 1))
print(f"[ok]   {path}")

patch_once(
SHARED,
"public static boolean disableVoiceAudioEffects;",
"public static boolean disableVoiceAudioEffects;\n    public static boolean aizanRawAudioEnabled = true;",
"aizanRawAudioEnabled",
)
patch_once(
JAVA,
"final boolean effects = !SharedConfig.disableVoiceAudioEffects;",
"final boolean effects = SharedConfig.aizanRawAudioEnabled ? false : !SharedConfig.disableVoiceAudioEffects;",
"aizanRawAudioEnabled",
)
patch_once(
CXX,
".isConference = (bool) conference,\n    };",
".isConference = (bool) conference,\n    };\n    descriptor.outgoingAudioBitrateKbit = 96;",
"outgoingAudioBitrateKbit = 96",
)
patch_once(
TGC_H,
"void SetRuntimeSetting(webrtc::AudioProcessing::RuntimeSetting setting) override;\n",
"void SetRuntimeSetting(webrtc::AudioProcessing::RuntimeSetting setting) override;\n    bool aizanEnabled = true;\n    void applyAizanSaturation(float *samples, int numSamples);\n",
"applyAizanSaturation",
)
patch_once(
TGC_C,
"if (_externalAudioSamplesMutex && _externalAudioSamples) {",
"if (aizanEnabled) { applyAizanSaturation(buffer->channels()[0], (int)buffer->num_frames()); }\n    if (_externalAudioSamplesMutex && _externalAudioSamples) {",
"applyAizanSaturation",
)
