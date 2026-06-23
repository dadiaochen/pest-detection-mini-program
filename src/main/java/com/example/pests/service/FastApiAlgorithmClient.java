package com.example.pests.service;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

@Component
public class FastApiAlgorithmClient {

    private final RestTemplate restTemplate;
    private final String baseUrl;
    private final String predictPath;
    private final String preprocessPath;

    public FastApiAlgorithmClient(
            @Value("${app.inference.fastapi-base-url:http://127.0.0.1:8000}") String baseUrl,
            @Value("${app.inference.predict-path:/predict}") String predictPath,
            @Value("${app.inference.preprocess-path:/preprocess}") String preprocessPath,
            @Value("${app.inference.connect-timeout-ms:3000}") int connectTimeoutMs,
            @Value("${app.inference.read-timeout-ms:120000}") int readTimeoutMs) {
        this.baseUrl = trimTrailingSlash(baseUrl);
        this.predictPath = ensureLeadingSlash(predictPath);
        this.preprocessPath = ensureLeadingSlash(preprocessPath);

        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(connectTimeoutMs);
        factory.setReadTimeout(readTimeoutMs);
        this.restTemplate = new RestTemplate(factory);
    }

    public String predict(Path imagePath) throws IOException {
        byte[] fileBytes = Files.readAllBytes(imagePath);
        return postMultipart(predictPath, fileBytes, imagePath.getFileName().toString());
    }

    public String preprocess(MultipartFile file) throws IOException {
        String fileName = file.getOriginalFilename();
        if (fileName == null || fileName.isBlank()) {
            fileName = "upload.jpg";
        }
        return postMultipart(preprocessPath, file.getBytes(), fileName);
    }

    private String postMultipart(String path, byte[] fileBytes, String fileName) {
        ByteArrayResource fileResource = new ByteArrayResource(fileBytes) {
            @Override
            public String getFilename() {
                return fileName;
            }
        };

        HttpHeaders fileHeaders = new HttpHeaders();
        fileHeaders.setContentType(MediaType.APPLICATION_OCTET_STREAM);
        fileHeaders.setContentDispositionFormData("file", fileName);

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", new HttpEntity<>(fileResource, fileHeaders));

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        try {
            ResponseEntity<String> response = restTemplate.exchange(
                    baseUrl + path,
                    HttpMethod.POST,
                    new HttpEntity<>(body, headers),
                    String.class);

            if (!response.getStatusCode().is2xxSuccessful() || response.getBody() == null) {
                throw new IllegalStateException("FastAPI service returned an unexpected status: " + response.getStatusCode());
            }

            return response.getBody();
        } catch (RestClientException ex) {
            throw new IllegalStateException("Failed to call FastAPI service: " + ex.getMessage(), ex);
        }
    }

    private String trimTrailingSlash(String value) {
        if (value == null || value.isBlank()) {
            return "http://127.0.0.1:8000";
        }
        return value.endsWith("/") ? value.substring(0, value.length() - 1) : value;
    }

    private String ensureLeadingSlash(String value) {
        if (value == null || value.isBlank()) {
            return "/";
        }
        return value.startsWith("/") ? value : "/" + value;
    }
}