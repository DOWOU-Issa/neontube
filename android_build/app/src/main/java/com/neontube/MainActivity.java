package com.neontube;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.text.TextUtils;
import android.util.Log;
import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ProgressBar;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.fragment.app.Fragment;
import androidx.fragment.app.FragmentManager;
import androidx.fragment.app.FragmentTransaction;

import com.chaquo.python.PyObject;
import com.chaquo.python.android.AndroidPlatform;
import com.chaquo.python.Python;
import com.google.android.material.bottomnavigation.BottomNavigationView;

import org.json.JSONObject;

import java.io.File;

public class MainActivity extends AppCompatActivity {
    
    private static final String TAG = "NeonTube";
    private static final int PERMISSION_REQUEST_CODE = 1001;
    
    // UI Components
    private EditText urlInput;
    private Spinner qualitySpinner;
    private Spinner subtitleSpinner;
    private Spinner formatSpinner;
    private Button downloadButton;
    private Button pasteButton;
    private ProgressBar progressBar;
    private TextView statusText;
    private BottomNavigationView bottomNavigation;
    
    // Python instance
    private Python python;
    private PyObject downloaderModule;
    
    // Download directory
    private File downloadDir;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        
        // Initialize Python
        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(this));
        }
        python = Python.getInstance();
        
        // Setup UI
        setupUI();
        
        // Setup navigation
        setupNavigation();
        
        // Check permissions
        checkPermissions();
        
        // Handle intent (for YouTube links from other apps)
        handleIntent();
        
        // Setup download directory
        setupDownloadDirectory();
    }
    
    private void setupUI() {
        urlInput = findViewById(R.id.url_input);
        qualitySpinner = findViewById(R.id.quality_spinner);
        subtitleSpinner = findViewById(R.id.subtitle_spinner);
        formatSpinner = findViewById(R.id.format_spinner);
        downloadButton = findViewById(R.id.download_button);
        pasteButton = findViewById(R.id.paste_button);
        progressBar = findViewById(R.id.progress_bar);
        statusText = findViewById(R.id.status_text);
        bottomNavigation = findViewById(R.id.bottom_navigation);
        
        // Setup quality spinner
        ArrayAdapter<CharSequence> qualityAdapter = ArrayAdapter.createFromResource(
                this, R.array.quality_options, android.R.layout.simple_spinner_item);
        qualityAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        qualitySpinner.setAdapter(qualityAdapter);
        
        // Setup subtitle spinner
        ArrayAdapter<CharSequence> subtitleAdapter = ArrayAdapter.createFromResource(
                this, R.array.subtitle_options, android.R.layout.simple_spinner_item);
        subtitleAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        subtitleSpinner.setAdapter(subtitleAdapter);
        
        // Setup format spinner
        ArrayAdapter<CharSequence> formatAdapter = ArrayAdapter.createFromResource(
                this, R.array.format_options, android.R.layout.simple_spinner_item);
        formatAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        formatSpinner.setAdapter(formatAdapter);
        
        // Setup button listeners
        downloadButton.setOnClickListener(v -> startDownload());
        pasteButton.setOnClickListener(v -> pasteFromClipboard());
    }
    
    private void setupNavigation() {
        bottomNavigation.setOnItemSelectedListener(item -> {
            int itemId = item.getItemId();
            
            if (itemId == R.id.nav_home) {
                // Show home screen
                showHomeScreen();
                return true;
            } else if (itemId == R.id.nav_gallery) {
                // Show gallery fragment
                showFragment(new GalleryFragment());
                return true;
            } else if (itemId == R.id.nav_settings) {
                // Show settings fragment
                showFragment(new SettingsFragment());
                return true;
            }
            
            return false;
        });
    }
    
    private void showHomeScreen() {
        // Hide fragment container and show home UI
        findViewById(R.id.fragment_container).setVisibility(View.GONE);
        findViewById(R.id.scroll_view).setVisibility(View.VISIBLE);
        
        // Clear any existing fragments
        try {
            FragmentManager fragmentManager = getSupportFragmentManager();
            Fragment existingFragment = fragmentManager.findFragmentById(R.id.fragment_container);
            if (existingFragment != null) {
                fragmentManager.beginTransaction()
                        .remove(existingFragment)
                        .commitAllowingStateLoss();
            }
        } catch (Exception e) {
            // Ignore fragment manager errors
        }
    }
    
    private void showFragment(Fragment fragment) {
        // Hide home UI
        findViewById(R.id.scroll_view).setVisibility(View.GONE);
        
        // Show fragment container
        findViewById(R.id.fragment_container).setVisibility(View.VISIBLE);
        
        // Show fragment using simple replace
        try {
            FragmentManager fragmentManager = getSupportFragmentManager();
            fragmentManager.beginTransaction()
                    .replace(R.id.fragment_container, fragment)
                    .commitAllowingStateLoss();
        } catch (Exception e) {
            // Ignore fragment manager errors
        }
    }
    
    private void checkPermissions() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.WRITE_EXTERNAL_STORAGE)
                    != PackageManager.PERMISSION_GRANTED ||
                    ContextCompat.checkSelfPermission(this, Manifest.permission.READ_EXTERNAL_STORAGE)
                    != PackageManager.PERMISSION_GRANTED) {
                ActivityCompat.requestPermissions(this,
                        new String[]{
                                Manifest.permission.WRITE_EXTERNAL_STORAGE,
                                Manifest.permission.READ_EXTERNAL_STORAGE
                        },
                        PERMISSION_REQUEST_CODE);
            }
        }
    }
    
    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == PERMISSION_REQUEST_CODE) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                Toast.makeText(this, "Permissions accordées", Toast.LENGTH_SHORT).show();
            } else {
                Toast.makeText(this, "Permissions refusées", Toast.LENGTH_SHORT).show();
            }
        }
    }
    
    private void setupDownloadDirectory() {
        // Use Downloads directory
        downloadDir = Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOWNLOADS + "/NeonTube");
        if (!downloadDir.exists()) {
            downloadDir.mkdirs();
        }
        Log.d(TAG, "Download directory: " + downloadDir.getAbsolutePath());
    }
    
    private void handleIntent() {
        Intent intent = getIntent();
        String action = intent.getAction();
        String type = intent.getType();
        
        if (Intent.ACTION_SEND.equals(action) && type != null) {
            if ("text/plain".equals(type)) {
                String sharedText = intent.getStringExtra(Intent.EXTRA_TEXT);
                if (sharedText != null) {
                    urlInput.setText(extractYouTubeUrl(sharedText));
                }
            }
        } else if (Intent.ACTION_VIEW.equals(action)) {
            Uri uri = intent.getData();
            if (uri != null) {
                urlInput.setText(uri.toString());
            }
        }
    }
    
    private String extractYouTubeUrl(String text) {
        // Extract YouTube URL from text
        if (text.contains("youtube.com") || text.contains("youtu.be")) {
            String[] parts = text.split("\\s+");
            for (String part : parts) {
                if (part.contains("youtube.com") || part.contains("youtu.be")) {
                    return part;
                }
            }
        }
        return text;
    }
    
    private void pasteFromClipboard() {
        android.content.ClipboardManager clipboard = (android.content.ClipboardManager)
                getSystemService(android.content.Context.CLIPBOARD_SERVICE);
        android.content.ClipData clip = clipboard.getPrimaryClip();
        if (clip != null && clip.getItemCount() > 0) {
            CharSequence text = clip.getItemAt(0).getText();
            if (text != null) {
                urlInput.setText(extractYouTubeUrl(text.toString()));
                Toast.makeText(this, "URL collée", Toast.LENGTH_SHORT).show();
            }
        }
    }
    
    private void startDownload() {
        String url = urlInput.getText().toString().trim();
        if (TextUtils.isEmpty(url)) {
            Toast.makeText(this, "Veuillez entrer une URL YouTube", Toast.LENGTH_SHORT).show();
            return;
        }
        
        // Get selected options
        String quality = qualitySpinner.getSelectedItem().toString();
        String subtitle = subtitleSpinner.getSelectedItem().toString();
        String format = formatSpinner.getSelectedItem().toString();
        
        // Convert quality to Python format
        String pythonQuality = convertQualityToPython(quality);
        String pythonSubtitle = subtitle.equals("Aucun") ? null : convertSubtitleToPython(subtitle);
        String pythonFormat = format.equals("MP4 (Original)") ? "mp4" : format.toLowerCase();
        
        // Start download in background
        new Thread(() -> {
            try {
                // Load Python module
                downloaderModule = python.getModule("neontube_downloader");
                
                // Call download function
                PyObject result = downloaderModule.callAttr(
                        "download_video_wrapper",
                        url,
                        downloadDir.getAbsolutePath(),
                        pythonQuality,
                        pythonSubtitle,
                        pythonFormat
                );
                
                // Parse result
                String resultJson = result.toString();
                JSONObject resultObj = new JSONObject(resultJson);
                
                // Update UI on main thread
                runOnUiThread(() -> {
                    try {
                        if (resultObj.getBoolean("success")) {
                            statusText.setText("Téléchargement terminé: " + resultObj.getString("title"));
                            progressBar.setProgress(100);
                            Toast.makeText(MainActivity.this, "Téléchargement réussi!", Toast.LENGTH_LONG).show();
                        } else {
                            statusText.setText("Erreur: " + resultObj.getString("error"));
                            Toast.makeText(MainActivity.this, "Erreur de téléchargement", Toast.LENGTH_LONG).show();
                        }
                    } catch (Exception e) {
                        Log.e(TAG, "Error parsing result", e);
                    }
                });
                
            } catch (Exception e) {
                Log.e(TAG, "Download error", e);
                runOnUiThread(() -> {
                    statusText.setText("Erreur: " + e.getMessage());
                    Toast.makeText(MainActivity.this, "Erreur: " + e.getMessage(), Toast.LENGTH_LONG).show();
                });
            }
        }).start();
        
        // Update UI
        progressBar.setVisibility(View.VISIBLE);
        progressBar.setProgress(0);
        statusText.setText("Téléchargement en cours...");
        downloadButton.setEnabled(false);
    }
    
    private String convertQualityToPython(String quality) {
        switch (quality) {
            case "Meilleure": return "best";
            case "1080p": return "1080p";
            case "720p": return "720p";
            case "480p": return "480p";
            case "360p": return "360p";
            case "Audio": return "audio";
            default: return "best";
        }
    }
    
    private String convertSubtitleToPython(String subtitle) {
        switch (subtitle) {
            case "Français": return "fr";
            case "Anglais": return "en";
            case "Espagnol": return "es";
            case "Allemand": return "de";
            case "Italien": return "it";
            case "Portugais": return "pt";
            default: return "fr";
        }
    }
}
