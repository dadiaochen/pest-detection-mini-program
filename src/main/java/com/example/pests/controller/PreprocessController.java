package com.example.pests.controller;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.Base64;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import com.example.pests.service.FastApiAlgorithmClient;

@RestController
@RequestMapping("/api/preprocess")
public class PreprocessController {

    private static final String DEFAULT_PYTHON_CMD = "D:\\soft\\conda\\envs\\yolosip\\python.exe";
    private static final String PYTHON_SCRIPT_PATH = Paths.get("algorithm", "image_pre.py").toAbsolutePath().toString();

    private final FastApiAlgorithmClient fastApiAlgorithmClient;

    @Value("${app.inference.mode:process}")
    private String inferenceMode;

    @Value("${app.inference.python-exec:}")
    private String configuredPythonExec;

    public PreprocessController(FastApiAlgorithmClient fastApiAlgorithmClient) {
        this.fastApiAlgorithmClient = fastApiAlgorithmClient;
    }

    @PostMapping("/image")
    public String preprocessImage(@RequestParam("file") MultipartFile file) {
        if ("fastapi".equalsIgnoreCase(inferenceMode)) {
            try {
                return fastApiAlgorithmClient.preprocess(file);
            } catch (Exception e) {
                e.printStackTrace();
                return "ERROR: " + e.getMessage();
            }
        }

        try {
            String tempDir = System.getProperty("java.io.tmpdir");
            String uuid = UUID.randomUUID().toString();
            File inputFile = new File(tempDir, uuid + "_input.jpg");
            File outputFile = new File(tempDir, uuid + "_output.jpg");
            file.transferTo(inputFile);

            ProcessBuilder pb = new ProcessBuilder(
                    getPythonCmd(),
                    PYTHON_SCRIPT_PATH,
                    inputFile.getAbsolutePath(),
                    outputFile.getAbsolutePath());
            pb.redirectErrorStream(true);
            Process process = pb.start();

            int exitCode = process.waitFor();
            if (exitCode == 0 && outputFile.exists()) {
                byte[] fileContent = Files.readAllBytes(outputFile.toPath());
                String base64Image = "data:image/jpeg;base64," + Base64.getEncoder().encodeToString(fileContent);
                inputFile.delete();
                outputFile.delete();
                return base64Image;
            }
            return "ERROR: Python script execution failed";
        } catch (Exception e) {
            e.printStackTrace();
            return "ERROR: " + e.getMessage();
        }
    }

    private String getPythonCmd() {
        if (configuredPythonExec == null || configuredPythonExec.isBlank()) {
            return DEFAULT_PYTHON_CMD;
        }
        return configuredPythonExec;
    }
}