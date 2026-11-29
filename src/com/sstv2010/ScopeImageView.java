package com.sstv2010;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Rect;
import android.os.Build;
import android.util.AttributeSet;
import android.view.View;

public class ScopeImageView extends View {
    private Bitmap mBitmap;
    private final Rect mSrc = new Rect();
    private final Rect mDst = new Rect();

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
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.HONEYCOMB) {
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
        }
    }

    public void setScopeBitmap(Bitmap bm) {
        mBitmap = bm;
        invalidate();
    }

    @Override
    protected void onDraw(Canvas canvas) {
        Bitmap bm = mBitmap;
        if (bm == null) return;
        int vw = getWidth();
        int vh = getHeight();
        int bw = bm.getWidth();
        int bh = bm.getHeight();
        if (bw <= 0 || bh <= 0 || vw <= 0 || vh <= 0) return;
        float scale = vw / (float) bw; // width-fit: 1:1 pixel ratio, height may overflow
        int scaledW = (int) (bw * scale);
        int scaledH = (int) (bh * scale);
        int left = (vw - scaledW) / 2;
        int top = vh - scaledH; // bottom-align: new pixels start at bottom
        if (left < 0) left = 0;
        mSrc.set(0, 0, bw, bh);
        mDst.set(left, top, left + scaledW, top + scaledH);
        canvas.drawBitmap(bm, mSrc, mDst, null);
    }
}
