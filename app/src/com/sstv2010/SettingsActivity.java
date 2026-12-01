package com.sstv2010;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import com.sstv2010.ModeInterfaces.IModeInfo;
import com.sstv2010.Modes.ModeFactory;

public class SettingsActivity extends Activity {
    private static final int REQ_RX_DIR = 2101;
    private static final int REQ_TX_DIR = 2102;

    private CheckBox mAutoSave;
    private EditText mRxDir, mTxDir, mCustomBg;
    private Spinner mBg, mRxMode;
    private TextView mAppDir;

    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        try { getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN); } catch (Throwable ignore) {}
        setContentView(R.layout.settings);
        UiTheme.applyGlobalBackground(this);
        try { getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN); } catch (Throwable ignore) {}

        mAutoSave = (CheckBox) findViewById(R.id.set_auto_save_rx);
        mRxDir = (EditText) findViewById(R.id.set_rx_dir);
        mTxDir = (EditText) findViewById(R.id.set_tx_dir);
        mBg = (Spinner) findViewById(R.id.set_bg);
        mRxMode = (Spinner) findViewById(R.id.set_rx_mode);
        mCustomBg = (EditText) findViewById(R.id.set_custom_bg);
        mAppDir = (TextView) findViewById(R.id.set_app_dir);

        ArrayAdapter ad = new ArrayAdapter(this, android.R.layout.simple_spinner_item, UiTheme.BG_LABELS);
        ad.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        mBg.setAdapter(ad);

        try {
            IModeInfo[] modes = ModeFactory.getModeInfoList();
            String[] names = new String[modes.length];
            for (int i = 0; i < modes.length; i++) {
                names[i] = modes[i].getModeName();
            }
            ArrayAdapter ma = new ArrayAdapter(this, android.R.layout.simple_spinner_item, names);
            ma.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
            mRxMode.setAdapter(ma);
            String saved = AppSettings.defaultRxMode(this);
            int sel = 0;
            if (saved != null && saved.length() > 0) {
                for (int i = 0; i < modes.length; i++) {
                    if (saved.equals(modes[i].getModeName())) { sel = i; break; }
                }
            } else {
                for (int i = 0; i < modes.length; i++) {
                    if ("Robot 36".equals(modes[i].getModeName())) { sel = i; break; }
                }
            }
            mRxMode.setSelection(sel);
        } catch (Throwable t) {
            Toast.makeText(this, "Cannot load modes: " + t, Toast.LENGTH_SHORT).show();
        }

        Button save = (Button) findViewById(R.id.set_save);
        Button reset = (Button) findViewById(R.id.set_reset);
        Button browseRx = (Button) findViewById(R.id.set_browse_rx);
        Button browseTx = (Button) findViewById(R.id.set_browse_tx);
        Button applyCustom = (Button) findViewById(R.id.set_apply_custom_bg);
        save.setOnClickListener(new View.OnClickListener(){ public void onClick(View v){ saveSettings(); }});
        reset.setOnClickListener(new View.OnClickListener(){ public void onClick(View v){ resetDefaults(); }});
        if (browseRx != null) browseRx.setOnClickListener(new View.OnClickListener(){ public void onClick(View v){ pickDir(REQ_RX_DIR, safeText(mRxDir, StoragePaths.defaultRxImageDir(SettingsActivity.this))); }});
        if (browseTx != null) browseTx.setOnClickListener(new View.OnClickListener(){ public void onClick(View v){ pickDir(REQ_TX_DIR, safeText(mTxDir, StoragePaths.defaultTxAudioDir(SettingsActivity.this))); }});
        if (applyCustom != null) applyCustom.setOnClickListener(new View.OnClickListener(){ public void onClick(View v){ applyCustomColor(); }});
        load();

        // keep keyboard hidden if focus lands on edittexts
        hideKeyboard();
    }

    protected void onResume() {
        super.onResume();
        UiTheme.applyGlobalBackground(this);
        hideKeyboard();
    }

    private void hideKeyboard() {
        try { getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN); } catch (Throwable ignore) {}
        try {
            View v = getCurrentFocus();
            if (v != null) {
                android.view.inputmethod.InputMethodManager imm = (android.view.inputmethod.InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
                if (imm != null) imm.hideSoftInputFromWindow(v.getWindowToken(), 0);
                v.clearFocus();
            }
        } catch (Throwable ignore) {}
    }

    private void pickDir(int req, String initial) {
        try {
            Intent i = new Intent(this, FolderPickerActivity.class);
            i.putExtra(FolderPickerActivity.EXTRA_INITIAL_PATH, initial);
            startActivityForResult(i, req);
        } catch (Throwable t) {
            Toast.makeText(this, "Cannot open folder picker", Toast.LENGTH_SHORT).show();
        }
    }

    protected void onActivityResult(int req, int res, Intent data) {
        if (res != RESULT_OK || data == null) return;
        String p = data.getStringExtra(FolderPickerActivity.EXTRA_RESULT_PATH);
        if (p == null || p.length() == 0) return;
        if (req == REQ_RX_DIR && mRxDir != null) mRxDir.setText(visiblePath(p));
        else if (req == REQ_TX_DIR && mTxDir != null) mTxDir.setText(visiblePath(p));
    }

    private void load() {
        try { mAutoSave.setChecked(AppSettings.autoSaveRx(this)); } catch (Throwable ignore) {}
        try { mRxDir.setText(visiblePath(AppSettings.rxImageDir(this))); } catch (Throwable ignore) {}
        try { mTxDir.setText(visiblePath(AppSettings.txAudioDir(this))); } catch (Throwable ignore) {}
        try { mCustomBg.setText(AppSettings.customBackground(this)); } catch (Throwable ignore) {}
        try {
            java.io.File f = StoragePaths.appFilesDir(this);
            mAppDir.setText(getString(R.string.settings_app_folder) + ": " + (f != null ? f.getAbsolutePath() : "(unavailable)"));
        } catch (Throwable ignore) {}
        try {
            mBg.setSelection(UiTheme.indexForKey(AppSettings.globalBackground(this)));
        } catch (Throwable ignore) {}
        try {
            String saved = AppSettings.defaultRxMode(this);
            if (saved != null && saved.length() > 0 && mRxMode != null) {
                for (int i = 0; i < mRxMode.getAdapter().getCount(); i++) {
                    if (saved.equals(mRxMode.getAdapter().getItem(i))) { mRxMode.setSelection(i); break; }
                }
            }
        } catch (Throwable ignore) {}
    }

    private void applyCustomColor() {
        try {
            String hex = mCustomBg.getText() != null ? mCustomBg.getText().toString().trim() : "";
            if (hex.length() == 0) {
                AppSettings.setCustomBackground(this, "");
                Toast.makeText(this, "Custom color cleared", Toast.LENGTH_SHORT).show();
            } else {
                int color = UiTheme.parseColor(hex);
                if (color == 0) {
                    Toast.makeText(this, "Invalid color format (use #RRGGBB or #AARRGGBB)", Toast.LENGTH_SHORT).show();
                    return;
                }
                AppSettings.setCustomBackground(this, hex);
                AppSettings.setGlobalBackground(this, UiTheme.BG_OLED);
                mBg.setSelection(0);
                UiTheme.applyGlobalBackground(this);
                Toast.makeText(this, "Custom color applied", Toast.LENGTH_SHORT).show();
            }
        } catch (Throwable t) {
            Toast.makeText(this, "Error: " + t, Toast.LENGTH_SHORT).show();
        }
    }

    private void saveSettings() {
        try {
            AppSettings.setAutoSaveRx(this, mAutoSave.isChecked());
            String rx = StoragePaths.resolveDir(safeText(mRxDir, StoragePaths.defaultRxImageDir(this)), StoragePaths.defaultRxImageDir(this)).getAbsolutePath();
            String tx = StoragePaths.resolveDir(safeText(mTxDir, StoragePaths.defaultTxAudioDir(this)), StoragePaths.defaultTxAudioDir(this)).getAbsolutePath();
            AppSettings.setRxImageDir(this, rx);
            AppSettings.setTxAudioDir(this, tx);
            AppSettings.setGlobalBackground(this, UiTheme.keyForIndex(mBg.getSelectedItemPosition()));
            try {
                if (mRxMode != null) {
                    AppSettings.setDefaultRxMode(this, String.valueOf(mRxMode.getSelectedItem()));
                }
            } catch (Throwable ignore) {}
            // reflect normalized paths
            mRxDir.setText(visiblePath(rx)); mTxDir.setText(visiblePath(tx));
            Toast.makeText(this, R.string.settings_saved, Toast.LENGTH_SHORT).show();
            finish();
        } catch (Throwable t) {
            Toast.makeText(this, "Save failed: " + t, Toast.LENGTH_LONG).show();
        }
    }

    private void resetDefaults() {
        try {
            mAutoSave.setChecked(false);
            mRxDir.setText(visiblePath(StoragePaths.defaultRxImageDir(this)));
            mTxDir.setText(visiblePath(StoragePaths.defaultTxAudioDir(this)));
            mBg.setSelection(UiTheme.indexForKey(UiTheme.BG_OLED));
            try {
                if (mRxMode != null) {
                    for (int i = 0; i < mRxMode.getAdapter().getCount(); i++) {
                        if ("Robot 36".equals(String.valueOf(mRxMode.getAdapter().getItem(i)))) { mRxMode.setSelection(i); break; }
                    }
                }
            } catch (Throwable ignore) {}
            Toast.makeText(this, R.string.settings_reset, Toast.LENGTH_SHORT).show();
        } catch (Throwable ignore) {}
    }

    private String safeText(EditText e, String def) {
        try {
            String v = e.getText() != null ? e.getText().toString().trim() : "";
            return v.length() == 0 ? def : v;
        } catch (Throwable t) { return def; }
    }

    private String visiblePath(String absPath) {
        if (absPath == null || absPath.length() == 0) return absPath;
        try {
            java.io.File root = android.os.Environment.getExternalStorageDirectory();
            if (root != null) {
                String rootPath = root.getAbsolutePath();
                if (absPath.startsWith(rootPath)) {
                    String rel = absPath.substring(rootPath.length());
                    if (rel.startsWith("/")) rel = rel.substring(1);
                    if (rel.length() == 0) return "/";
                    return rel;
                }
            }
        } catch (Throwable ignore) {}
        return absPath;
    }
}
