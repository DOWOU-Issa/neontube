package com.neontube;

import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.content.FileProvider;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import java.io.File;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;

public class GalleryFragment extends Fragment {
    
    private RecyclerView recyclerView;
    private TextView galleryCount;
    private TextView emptyMessage;
    private VideoAdapter adapter;
    private List<VideoItem> videoList;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_gallery, container, false);
        
        recyclerView = view.findViewById(R.id.gallery_recycler);
        galleryCount = view.findViewById(R.id.gallery_count);
        emptyMessage = view.findViewById(R.id.empty_message);
        
        // Setup RecyclerView
        recyclerView.setLayoutManager(new LinearLayoutManager(getContext()));
        videoList = new ArrayList<>();
        adapter = new VideoAdapter(videoList);
        recyclerView.setAdapter(adapter);
        
        // Load videos
        loadDownloadedVideos();
        
        return view;
    }
    
    @Override
    public void onResume() {
        super.onResume();
        // Refresh videos when fragment becomes visible
        loadDownloadedVideos();
    }
    
    private void loadDownloadedVideos() {
        videoList.clear();
        
        // Get download directory
        File downloadDir = Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOWNLOADS + "/NeonTube");
        
        if (downloadDir.exists() && downloadDir.isDirectory()) {
            File[] files = downloadDir.listFiles();
            if (files != null && files.length > 0) {
                for (File file : files) {
                    if (file.isFile() && isVideoFile(file)) {
                        VideoItem item = new VideoItem(
                                file.getName(),
                                file.getAbsolutePath(),
                                new Date(file.lastModified()),
                                file.length()
                        );
                        videoList.add(item);
                    }
                }
            }
        }
        
        // Update UI
        if (videoList.isEmpty()) {
            emptyMessage.setVisibility(View.VISIBLE);
            recyclerView.setVisibility(View.GONE);
            galleryCount.setText("0 vidéos");
        } else {
            emptyMessage.setVisibility(View.GONE);
            recyclerView.setVisibility(View.VISIBLE);
            galleryCount.setText(videoList.size() + " vidéo" + (videoList.size() > 1 ? "s" : ""));
        }
        
        adapter.notifyDataSetChanged();
    }
    
    private boolean isVideoFile(File file) {
        String name = file.getName().toLowerCase();
        return name.endsWith(".mp4") || name.endsWith(".mkv") || 
               name.endsWith(".webm") || name.endsWith(".avi") ||
               name.endsWith(".mov") || name.endsWith(".wmv");
    }
    
    // Video item model
    private static class VideoItem {
        String title;
        String path;
        Date date;
        long size;
        
        VideoItem(String title, String path, Date date, long size) {
            this.title = title;
            this.path = path;
            this.date = date;
            this.size = size;
        }
    }
    
    // Adapter for RecyclerView
    private class VideoAdapter extends RecyclerView.Adapter<VideoAdapter.VideoViewHolder> {
        private List<VideoItem> items;
        
        VideoAdapter(List<VideoItem> items) {
            this.items = items;
        }
        
        @NonNull
        @Override
        public VideoViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            View view = LayoutInflater.from(parent.getContext())
                    .inflate(R.layout.item_video, parent, false);
            return new VideoViewHolder(view);
        }
        
        @Override
        public void onBindViewHolder(@NonNull VideoViewHolder holder, int position) {
            VideoItem item = items.get(position);
            holder.titleTextView.setText(item.title);
            
            SimpleDateFormat sdf = new SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.getDefault());
            String dateStr = sdf.format(item.date);
            holder.infoTextView.setText("Taille: " + formatFileSize(item.size));
            holder.dateTextView.setText("Téléchargé le: " + dateStr);
            
            // Set play video function
            holder.playButton.setOnClickListener(v -> playVideo(item));
            
            // Share button
            holder.shareButton.setOnClickListener(v -> shareVideo(item));
            
            // Delete button
            holder.deleteButton.setOnClickListener(v -> deleteVideo(item, position));
        }
        
        private void playVideo(VideoItem item) {
            try {
                File videoFile = new File(item.path);
                if (videoFile.exists()) {
                    Uri videoUri;
                    
                    // Try multiple methods for URI creation
                    try {
                        // Use FileProvider for Android 7.0+ to handle special characters
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                            videoUri = FileProvider.getUriForFile(
                                    requireContext(),
                                    "com.neontube.fileprovider",
                                    videoFile
                            );
                        } else {
                            videoUri = Uri.fromFile(videoFile);
                        }
                    } catch (Exception e) {
                        // Final fallback to file URI
                        videoUri = Uri.fromFile(videoFile);
                    }
                    
                    Intent intent = new Intent(Intent.ACTION_VIEW);
                    intent.setDataAndType(videoUri, "video/*");
                    intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    
                    // Check if there's an app to handle the video
                    if (intent.resolveActivity(requireContext().getPackageManager()) != null) {
                        startActivity(intent);
                    } else {
                        android.widget.Toast.makeText(requireContext(), 
                                "Aucune application de lecture vidéo trouvée", 
                                android.widget.Toast.LENGTH_SHORT).show();
                    }
                } else {
                    android.widget.Toast.makeText(requireContext(), 
                            "Fichier vidéo introuvable", 
                            android.widget.Toast.LENGTH_SHORT).show();
                }
            } catch (Exception e) {
                android.widget.Toast.makeText(requireContext(), 
                        "Erreur lors de la lecture", 
                        android.widget.Toast.LENGTH_SHORT).show();
            }
        }
        
        private void shareVideo(VideoItem item) {
            try {
                File videoFile = new File(item.path);
                if (videoFile.exists()) {
                    Uri videoUri;
                    
                    // Try multiple methods for URI creation
                    try {
                        // Use FileProvider for Android 7.0+ to handle special characters
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                            videoUri = FileProvider.getUriForFile(
                                    requireContext(),
                                    "com.neontube.fileprovider",
                                    videoFile
                            );
                        } else {
                            videoUri = Uri.fromFile(videoFile);
                        }
                    } catch (Exception e) {
                        // Final fallback to file URI
                        videoUri = Uri.fromFile(videoFile);
                    }
                    
                    Intent shareIntent = new Intent(Intent.ACTION_SEND);
                    shareIntent.setType("video/*");
                    shareIntent.putExtra(Intent.EXTRA_STREAM, videoUri);
                    shareIntent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    shareIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    
                    startActivity(Intent.createChooser(shareIntent, "Partager la vidéo"));
                } else {
                    android.widget.Toast.makeText(requireContext(), 
                            "Fichier vidéo introuvable", 
                            android.widget.Toast.LENGTH_SHORT).show();
                }
            } catch (Exception e) {
                android.widget.Toast.makeText(requireContext(), 
                        "Erreur lors du partage", 
                        android.widget.Toast.LENGTH_SHORT).show();
            }
        }
        
        private void deleteVideo(VideoItem item, int position) {
            File file = new File(item.path);
            if (file.delete()) {
                items.remove(position);
                notifyItemRemoved(position);
                notifyItemRangeChanged(position, items.size());
                loadDownloadedVideos();
                android.widget.Toast.makeText(requireContext(), 
                        "Vidéo supprimée", 
                        android.widget.Toast.LENGTH_SHORT).show();
            }
        }
        
        @Override
        public int getItemCount() {
            return items.size();
        }
        
        private String formatFileSize(long size) {
            if (size < 1024) return size + " B";
            if (size < 1024 * 1024) return String.format(Locale.getDefault(), "%.1f KB", size / 1024.0);
            if (size < 1024 * 1024 * 1024) return String.format(Locale.getDefault(), "%.1f MB", size / (1024.0 * 1024));
            return String.format(Locale.getDefault(), "%.1f GB", size / (1024.0 * 1024 * 1024));
        }
        
        class VideoViewHolder extends RecyclerView.ViewHolder {
            TextView titleTextView;
            TextView infoTextView;
            TextView dateTextView;
            android.widget.Button playButton;
            android.widget.Button shareButton;
            android.widget.Button deleteButton;
            
            VideoViewHolder(View itemView) {
                super(itemView);
                titleTextView = itemView.findViewById(R.id.video_title);
                infoTextView = itemView.findViewById(R.id.video_info);
                dateTextView = itemView.findViewById(R.id.video_date);
                playButton = itemView.findViewById(R.id.play_button);
                shareButton = itemView.findViewById(R.id.share_button);
                deleteButton = itemView.findViewById(R.id.delete_button);
            }
        }
    }
}
