package com.neontube;

import android.os.Bundle;
import android.os.Environment;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.Spinner;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import java.io.File;

public class SettingsFragment extends Fragment {
    
    private TextView downloadDirText;
    private Button changeDirButton;
    private Spinner qualitySpinner;
    private File downloadDir;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_settings, container, false);
        
        downloadDirText = view.findViewById(R.id.download_dir_text);
        changeDirButton = view.findViewById(R.id.change_dir_button);
        qualitySpinner = view.findViewById(R.id.default_quality_spinner);
        
        // Setup download directory
        downloadDir = Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOWNLOADS + "/NeonTube");
        downloadDirText.setText(downloadDir.getAbsolutePath());
        
        // Setup quality spinner
        ArrayAdapter<CharSequence> qualityAdapter = ArrayAdapter.createFromResource(
                requireContext(),
                R.array.quality_options,
                android.R.layout.simple_spinner_item
        );
        qualityAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        qualitySpinner.setAdapter(qualityAdapter);
        
        // Change directory button (simplified version)
        changeDirButton.setOnClickListener(v -> {
            // For now, just show a toast - full directory picker would require more permissions
            android.widget.Toast.makeText(getContext(), 
                    "Sélection de dossier simplifiée: " + downloadDir.getAbsolutePath(), 
                    android.widget.Toast.LENGTH_SHORT).show();
        });
        
        return view;
    }
}
