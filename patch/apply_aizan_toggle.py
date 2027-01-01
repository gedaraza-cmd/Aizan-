import os, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
api_id = os.environ.get("TG_API_ID", "").strip()
api_hash = os.environ.get("TG_API_HASH", "").strip()

bg = root / "TMessagesProj/build.gradle"
if bg.exists():
    pass
t = bg.read_text(encoding="utf-8").replace('APP_NAME = "Telegram"', 'APP_NAME = "Aizan Telegram"')
if api_id: t = t.replace("APP_ID = 0", f"APP_ID = {api_id}")
if api_hash: t = t.replace('APP_HASH = ""', f'APP_HASH = "{api_hash}"')
bg.write_text(t, encoding="utf-8")

sx = root / "TMessagesProj/src/main/res/values/strings.xml"
if sx.exists():
    pass
sx.write_text(sx.read_text(encoding="utf-8").replace(">Telegram<", ">Aizan Telegram<"), encoding="utf-8")

hd = root / "TMessagesProj/src/main/java/org/telegram/messenger/aizan"
hd.mkdir(parents=True, exist_ok=True)

(hd / "AizanAudioGain.java").write_text("""package org.telegram.messenger.aizan;

public final class AizanAudioGain {
private static volatile boolean enabled = false;
private static volatile float gain = 1.0f;

private AizanAudioGain() {}

public static void setEnabled(boolean value) { enabled = value; }
public static boolean isEnabled() { return enabled; }

public static void setGain(float value) {
    gain = Math.max(0.2f, Math.min(4.0f, value));
}
public static float getGain() { return enabled ? gain : 1.0f; }

public static void applyGainToPcm16(byte[] pcm, int offset, int length) {
    if (!enabled || pcm == null || length <= 0) return;
    float g = gain;
    int end = Math.min(pcm.length - 1, offset + length - 1);
    for (int i = offset; i < end; i += 2) {
        int sample = (pcm[i + 1] << 8) | (pcm[i] & 0xFF);
        int scaled = Math.round(sample * g);
        if (scaled > 32767) scaled = 32767;
        else if (scaled < -32768) scaled = -32768;
        pcm[i] = (byte) (scaled & 0xFF);
        pcm[i + 1] = (byte) ((scaled >> 8) & 0xFF);
    }
}
}
""", encoding="utf-8")

(hd / "AizanMicButtonHelper.java").write_text("""package org.telegram.messenger.aizan;

import android.app.AlertDialog;
import android.content.Context;
import android.graphics.Color;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

public final class AizanMicButtonHelper {
private AizanMicButtonHelper() {}

public static Button createMicGainButton(Context context) {
    Button btn = new Button(context);
    refreshButtonLabel(btn);
    btn.setAllCaps(false);
    btn.setOnClickListener(v -> showMicGainDialog(context, btn));
    return btn;
}

public static void refreshButtonLabel(Button btn) {
    int pct = Math.round(AizanAudioGain.getGain() * 100);
    btn.setText("Mic: " + pct + "%");
}

public static void showMicGainDialog(Context context, Button anchorBtn) {
    LinearLayout layout = new LinearLayout(context);
    layout.setOrientation(LinearLayout.VERTICAL);
    int pad = Math.round(context.getResources().getDisplayMetrics().density * 16);
    layout.setPadding(pad, pad, pad, pad);

    TextView label = new TextView(context);
    label.setTextColor(Color.WHITE);
    int startPct = Math.round(AizanAudioGain.getGain() * 100);
    label.setText("Mic Gain: " + startPct + "% (Enabled: " + AizanAudioGain.isEnabled() + ")");
    layout.addView(label);

    SeekBar seekBar = new SeekBar(context);
    seekBar.setMax(380); // 20% to 400%
    seekBar.setProgress(Math.max(0, Math.min(380, startPct - 20)));
    layout.addView(seekBar);

    LinearLayout row = new LinearLayout(context);
    row.setOrientation(LinearLayout.HORIZONTAL);
    row.setGravity(Gravity.CENTER);

    Button minusBtn = new Button(context);
    minusBtn.setText("-20%");
    minusBtn.setOnClickListener(v -> {
        int next = Math.max(0, seekBar.getProgress() - 20);
        seekBar.setProgress(next);
    });

    Button plusBtn = new Button(context);
    plusBtn.setText("+20%");
    plusBtn.setOnClickListener(v -> {
        int next = Math.min(380, seekBar.getProgress() + 20);
        seekBar.setProgress(next);
    });

    Button toggleBtn = new Button(context);
    toggleBtn.setText(AizanAudioGain.isEnabled() ? "OFF" : "ON");
    toggleBtn.setOnClickListener(v -> {
        boolean nextState = !AizanAudioGain.isEnabled();
        AizanAudioGain.setEnabled(nextState);
        toggleBtn.setText(nextState ? "OFF" : "ON");
        int pct = seekBar.getProgress() + 20;
        label.setText("Mic Gain: " + pct + "% (Enabled: " + nextState + ")");
        if (anchorBtn != null) refreshButtonLabel(anchorBtn);
    });

    row.addView(minusBtn);
    row.addView(plusBtn);
    row.addView(toggleBtn);
    layout.addView(row);

    seekBar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
        @Override public void onProgressChanged(SeekBar sb, int progress, boolean fromUser) {
            int pct = progress + 20;
            AizanAudioGain.setGain(pct / 100.0f);
            AizanAudioGain.setEnabled(true);
            toggleBtn.setText("OFF");
            label.setText("Mic Gain: " + pct + "% (Enabled: true)");
            if (anchorBtn != null) refreshButtonLabel(anchorBtn);
        }
        @Override public void onStartTrackingTouch(SeekBar sb) {}
        @Override public void onStopTrackingTouch(SeekBar sb) {}
    });

    new AlertDialog.Builder(context)
            .setTitle("Aizan Mic Control")
            .setView(layout)
            .setPositiveButton("Done", null)
            .show();
}
}
""", encoding="utf-8")
print("Patched:", root)
