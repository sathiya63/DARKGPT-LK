package lk.darkgpt.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebSettings;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.view.ViewGroup;
import android.graphics.Color;
import android.text.InputType;

public class MainActivity extends Activity {
    private WebView webView;
    private android.content.SharedPreferences prefs;

    @Override public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences("darkgpt", MODE_PRIVATE);
        String saved = prefs.getString("server_url", "");
        if (saved.isEmpty()) showSetup(); else openServer(saved);
    }

    private void showSetup() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(48, 56, 48, 32);
        box.setBackgroundColor(Color.rgb(9, 11, 18));
        TextView title = new TextView(this);
        title.setText("DARKGPT-LK");
        title.setTextColor(Color.rgb(183, 139, 255));
        title.setTextSize(28);
        box.addView(title);
        TextView hint = new TextView(this);
        hint.setText("Enter your deployed HTTPS website address to connect the AI. The server must be deployed and have GEMINI_API_KEY configured.");
        hint.setTextColor(Color.WHITE);
        hint.setTextSize(15);
        LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(-1, -2);
        hp.topMargin = 20;
        box.addView(hint, hp);
        EditText url = new EditText(this);
        url.setSingleLine(true);
        url.setHint("https://your-app.example.com");
        url.setInputType(InputType.TYPE_TEXT_VARIATION_URI);
        url.setTextColor(Color.WHITE);
        url.setHintTextColor(Color.LTGRAY);
        LinearLayout.LayoutParams up = new LinearLayout.LayoutParams(-1, -2);
        up.topMargin = 24;
        box.addView(url, up);
        new AlertDialog.Builder(this).setView(box)
            .setCancelable(false)
            .setPositiveButton("CONNECT", (d, w) -> {
                String value = url.getText().toString().trim();
                if (value.matches("^https://[^\\s]+$")) {
                    prefs.edit().putString("server_url", value.replaceAll("/+$", "")).apply();
                    openServer(value);
                } else {
                    new AlertDialog.Builder(this).setMessage("Please enter a valid HTTPS address.").setPositiveButton("OK", (a,b) -> showSetup()).show();
                }
            }).show();
    }

    private void openServer(String url) {
        webView = new WebView(this);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient());
        setContentView(webView, new ViewGroup.LayoutParams(-1, -1));
        webView.loadUrl(url);
    }

    @Override public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }
}
