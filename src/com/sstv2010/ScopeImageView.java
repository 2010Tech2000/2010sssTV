package com.sstv2010;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.drawable.Drawable;
import android.util.AttributeSet;
import android.widget.ImageView;

public class ScopeImageView extends ImageView {
    public ScopeImageView(Context c) {
        super(c);
        init();
    }

    public ScopeImageView(Context c, AttributeSet a) {
        super(c, a);
        init();
    }

    public ScopeImageView(Context c, AttributeSet a, int d) {
        super(c, a, d);
        init();
    }

    private void init() {
        setScaleType(ScaleType.MATRIX);
        setImageMatrix(null);
    }

    @Override
    protected void onDraw(Canvas canvas) {
        Drawable d = getDrawable();
        if (d == null) return;
        float bw = d.getIntrinsicWidth();
        float bh = d.getIntrinsicHeight();
        if (bw <= 0f || bh <= 0f) return;
        float vw = getWidth();
        float vh = getHeight();
        if (vw <= 0f || vh <= 0f) return;
        float scale = vw / bw;
        float sh = bh * scale;
        float dy = vh - sh; // bottom-align: new pixels start at bottom
        canvas.save();
        canvas.translate(0f, dy);
        canvas.scale(scale, scale);
        d.draw(canvas);
        canvas.restore();
    }
}
