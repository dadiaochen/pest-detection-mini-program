package com.example.pests.service.impl;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import com.example.pests.entity.DetectionResult;
import com.example.pests.exception.FileProcessException;
import com.example.pests.repository.DetectionRepository;
import com.example.pests.service.DetectionService;
import com.example.pests.service.FastApiAlgorithmClient;

import jakarta.annotation.PostConstruct;

@Service
public class DetectionServiceImpl implements DetectionService {

    private static final String DEFAULT_PYTHON_EXEC = "D:\\soft\\conda\\python.exe";
    private static final String PYTHON_SCRIPT = Paths.get("algorithm", "api_predict.py").toAbsolutePath().toString();

    private final DetectionRepository detectionRepository;
    private final FastApiAlgorithmClient fastApiAlgorithmClient;

    @Value("${app.upload-dir}")
    private String uploadDir;

    @Value("${app.inference.mode:process}")
    private String inferenceMode;

    @Value("${app.inference.python-exec:}")
    private String configuredPythonExec;

    public DetectionServiceImpl(
            DetectionRepository detectionRepository,
            FastApiAlgorithmClient fastApiAlgorithmClient) {
        this.detectionRepository = detectionRepository;
        this.fastApiAlgorithmClient = fastApiAlgorithmClient;
    }

    @Override
    public DetectionResult processImage(MultipartFile file, String algorithm) {
        try {
            if (!Files.exists(Paths.get(uploadDir))) {
                Files.createDirectories(Paths.get(uploadDir));
            }

            String originalFilename = file.getOriginalFilename();
            if (originalFilename == null || originalFilename.isBlank()) {
                originalFilename = "upload.jpg";
            }

            String filename = UUID.randomUUID() + "_" + originalFilename;
            Path imagePath = Paths.get(uploadDir, filename);
            Files.copy(file.getInputStream(), imagePath);

            System.out.println("Image saved to: " + imagePath.toAbsolutePath());
            System.out.println("Selected algorithm: " + algorithm);
            System.out.println("Inference mode: " + inferenceMode);

            String jsonResult = callAlgorithm(imagePath);

            DetectionResult result = new DetectionResult();
            result.setUserId(1L);
            result.setImagePath(filename);
            result.setDetectionTime(LocalDateTime.now());
            result.setAlgorithm(resolveAlgorithmName(algorithm));
            result.setRawResult(jsonResult);

            return detectionRepository.save(result);
        } catch (IOException | IllegalStateException e) {
            e.printStackTrace();
            throw new FileProcessException("文件处理失败: " + e.getMessage());
        }
    }

    private String callAlgorithm(Path imagePath) throws IOException {
        if ("fastapi".equalsIgnoreCase(inferenceMode)) {
            return fastApiAlgorithmClient.predict(imagePath);
        }
        return callPythonAlgorithm(imagePath.toAbsolutePath().toString());
    }

    private String callPythonAlgorithm(String imagePath) {
        StringBuilder jsonResult = new StringBuilder();
        try {
            ProcessBuilder pb = new ProcessBuilder(getPythonExec(), PYTHON_SCRIPT, imagePath);
            pb.redirectErrorStream(true);

            Process process = pb.start();
            BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream(), "GBK"));
            String line;
            while ((line = reader.readLine()) != null) {
                System.out.println("Python output: " + line);
                String trimmed = line.trim();
                if (trimmed.startsWith("[") || trimmed.startsWith("{")) {
                    jsonResult.append(line);
                }
            }

            int exitCode = process.waitFor();
            if (exitCode != 0) {
                System.err.println("Python script exited with code: " + exitCode);
            }
        } catch (Exception e) {
            e.printStackTrace();
            return "[]";
        }

        String finalOutput = jsonResult.toString();
        return finalOutput.isEmpty() ? "[]" : finalOutput;
    }

    private String getPythonExec() {
        if (configuredPythonExec == null || configuredPythonExec.isBlank()) {
            return DEFAULT_PYTHON_EXEC;
        }
        return configuredPythonExec;
    }

    private String resolveAlgorithmName(String algorithm) {
        if (algorithm == null || algorithm.isBlank()) {
            return "My-EffNetV2";
        }
        return algorithm;
    }

    @PostConstruct
    public void checkWritePermission() {
        try {
            if (uploadDir != null && !Files.exists(Paths.get(uploadDir))) {
                Files.createDirectories(Paths.get(uploadDir));
            }
        } catch (Exception e) {
            System.err.println("Upload directory initialization failed: " + e.getMessage());
        }
    }
}