package com.sstv2010;

import android.app.Activity;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Shader;
import android.graphics.drawable.ShapeDrawable;
import android.graphics.drawable.shapes.RectShape;
import android.os.Build;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowManager;

public final class UiTheme {
    public static final String BG_OLED = "Oled";
    public static final String BG_BLUE = "Blue";
    public static final String BG_GREEN = "Green";
    public static final String BG_PURPLE = "Lpurple";
    public static final String BG_LIGHT = "Tight";
    public static final String BG_TEAL = "Teal";
    public static final String BG_HELL = "Hell";
    public static final String BG_DISCORD = "That blue chatting app";

    public static final String[] BG_KEYS = new String[] {
        BG_OLED, BG_BLUE, BG_GREEN, BG_PURPLE, BG_LIGHT, BG_TEAL, BG_HELL, BG_DISCORD
    };
    public static final String[] BG_LABELS = new String[] {
        "Oled", "Blue", "Green", "Purple", "Light", "Teal", "Hell", "Discord"
    };
    public static final int[] BG_COLORS = new int[] {
        0xFF000000, 0xFF304860, 0xFF3C504A, 0xFF62526D, 0xFF565557, 0xFF507470, 0xFF16000A, 0xFF36393E
    };

    private UiTheme() {}

    public static int indexForKey(String key) {
        if (key == null) return 0;
        for (int i = 0; i < BG_KEYS.length; i++) if (BG_KEYS[i].equals(key)) return i;
        // legacy values
        if ("default".equals(key)) return 0;
        if ("dark".equals(key)) return 0;
        if ("light".equals(key)) return 4;
        if ("black".equals(key)) return 0;
        if ("charcoal".equals(key)) return 0;
        if ("dark_blue".equals(key)) return 1;
        if ("dark_green".equals(key)) return 2;
        if ("dark_purple".equals(key)) return 3;
        if ("dark_red".equals(key)) return 6;
        if ("dark_brown".equals(key)) return 5;
        if ("dark_slate".equals(key)) return 5;
        return 0;
    }

    public static String keyForIndex(int idx) {
        if (idx < 0 || idx >= BG_KEYS.length) return BG_OLED;
        return BG_KEYS[idx];
    }

    public static void applyGlobalBackground(Activity a) {
        if (a == null) return;
        try {
            String custom = AppSettings.customBackground(a);
            if (custom != null && custom.length() > 0) {
                int color = parseColor(custom);
                if (color != 0) {
                    View root = a.getWindow() != null ? a.getWindow().getDecorView() : null;
                    if (root != null) root.setBackgroundColor(color);
                    try { View v = a.findViewById(android.R.id.content); if (v != null) v.setBackgroundColor(color); } catch (Throwable ignore) {}
                    return;
                }
            }
            String key = AppSettings.globalBackground(a);
            int idx = indexForKey(key);
            int color = BG_COLORS[idx];
            View root = a.getWindow() != null ? a.getWindow().getDecorView() : null;
            if (root != null) root.setBackgroundColor(color);
            try { View v = a.findViewById(android.R.id.content); if (v != null) v.setBackgroundColor(color); } catch (Throwable ignore) {}
            setSystemBarColors(a, color);
        } catch (Throwable ignore) {}
    }

    private static void setSystemBarColors(Activity a, int color) {
        if (a == null) return;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            try {
                Window w = a.getWindow();
                if (w != null) {
                    w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
                    w.setStatusBarColor(0x00000000); // translucent for gradient overlay
                    w.setNavigationBarColor(color);
                    applyStatusBarGradient(a, w);
                }
            } catch (Throwable ignore) {}
        }
    }

    private static void applyStatusBarGradient(Activity a, Window w) {
        try {
            final int startColor = 0xFFC0C0C0;
            final int endColor = 0xFF9A9A9A;
            final ViewGroup decor = (ViewGroup) w.getDecorView();
            if (decor == null) return;
            View existing = decor.findViewById(0x7F010001);
            if (existing != null) decor.removeView(existing);
            final ShapeDrawable grad = new ShapeDrawable(new RectShape());
            final View overlay = new View(a);
            overlay.setId(0x7F010001);
            overlay.setBackgroundDrawable(grad);
            ViewGroup.LayoutParams lp = new ViewGroup.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            decor.addView(overlay, lp);
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                decor.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
                    @Override
                    public WindowInsets onApplyWindowInsets(View v, WindowInsets insets) {
                        int top = insets.getSystemWindowInsetTop();
                        if (top > 0) {
                            ViewGroup.LayoutParams params = overlay.getLayoutParams();
                            if (params.height != top) {
                                params.height = top;
                                overlay.setLayoutParams(params);
                            }
                            grad.getPaint().setShader(new LinearGradient(0, 0, 0, top,
                                    new int[]{startColor, endColor}, null, Shader.TileMode.CLAMP));
                            overlay.invalidate();
                        }
                        return insets;
                    }
                });
            }
        } catch (Throwable ignore) {}
    }

    public static int parseColor(String hex) {
        try {
            String h = hex.trim();
            if (!h.startsWith("#")) return 0;
            h = h.substring(1);
            if (h.length() == 6) return android.graphics.Color.parseColor("#FF" + h);
            if (h.length() == 8) return android.graphics.Color.parseColor("#" + h);
        } catch (Throwable ignore) {}
        return 0;
    }
}
