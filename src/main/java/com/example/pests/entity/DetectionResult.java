package com.example.pests.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(
        name = "detection_result",
        indexes = {
                @Index(name = "idx_detection_user_time", columnList = "user_id, detection_time"),
                @Index(name = "idx_detection_time", columnList = "detection_time"),
                @Index(name = "idx_detection_algorithm_time", columnList = "algorithm, detection_time")
        }
)
public class DetectionResult {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "user_id", nullable = false)
    private Long userId;

    @Column(name = "image_path", nullable = false, length = 500)
    private String imagePath;

    @Column(nullable = false, length = 50)
    private String algorithm;

    @Column(name = "detection_time", nullable = false)
    private LocalDateTime detectionTime;

    @Column(name = "raw_result", columnDefinition = "TEXT")
    private String rawResult;

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public Long getUserId() { return userId; }
    public void setUserId(Long userId) { this.userId = userId; }

    public String getImagePath() { return imagePath; }
    public void setImagePath(String imagePath) { this.imagePath = imagePath; }

    public String getAlgorithm() { return algorithm; }
    public void setAlgorithm(String algorithm) { this.algorithm = algorithm; }

    public LocalDateTime getDetectionTime() { return detectionTime; }
    public void setDetectionTime(LocalDateTime detectionTime) { this.detectionTime = detectionTime; }

    public String getRawResult() { return rawResult; }
    public void setRawResult(String rawResult) { this.rawResult = rawResult; }
}
