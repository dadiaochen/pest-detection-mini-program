// src/main/java/com/pest/util/FileUploadUtil.java
package com.example.pests.util;

import com.example.pests.exception.FileProcessException;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.UUID;

public class FileUploadUtil {

    // 日期格式用于目录分级
    private static final DateTimeFormatter DATE_FORMATTER =
            DateTimeFormatter.ofPattern("yyyyMMdd");

    // 允许的文件类型白名单
    private static final String[] ALLOWED_EXTENSIONS = {
            "jpg", "jpeg", "png", "gif", "bmp"
    };

    /**
     * 通用文件上传方法
     * @param file 上传的文件对象
     * @param baseDir 基础存储目录（从配置读取）
     * @param subDir 业务子目录（如：detections/pests）
     * @return 存储的相对路径（不含基础目录）
     */
    public static String saveFile(MultipartFile file, String baseDir, String subDir) {
        try {
            // 1. 校验文件类型
            validateFileType(file);

            // 2. 生成存储路径
            Path fullPath = buildFilePath(baseDir, subDir, file.getOriginalFilename());

            // 3. 确保目录存在
            createDirectories(fullPath.getParent());

            // 4. 保存文件
            Files.copy(file.getInputStream(), fullPath);

            // 返回相对路径（示例：detections/20230920/abc123.jpg）
            return Paths.get(subDir)
                    .resolve(getDateDirectory())
                    .resolve(fullPath.getFileName())
                    .toString()
                    .replace("\\", "/");

        } catch (IOException e) {
            throw new FileProcessException("文件保存失败: " + e.getMessage());
        }
    }

    /**
     * 生成唯一文件名（UUID + 原始文件名）
     */
    private static String generateUniqueFilename(String originalFilename) {
        String extension = getFileExtension(originalFilename);
        String uuid = UUID.randomUUID().toString().replace("-", "");
        return uuid + "_" + originalFilename;
    }

    /**
     * 创建日期格式的子目录（示例：20230920）
     */
    private static String getDateDirectory() {
        return LocalDateTime.now().format(DATE_FORMATTER);
    }

    /**
     * 获取文件扩展名（小写）
     */
    private static String getFileExtension(String filename) {
        int dotIndex = filename.lastIndexOf(".");
        if (dotIndex > 0) {
            return filename.substring(dotIndex + 1).toLowerCase();
        }
        return "";
    }

    /**
     * 校验文件类型
     */
    private static void validateFileType(MultipartFile file) {
        String extension = getFileExtension(file.getOriginalFilename());
        for (String allowed : ALLOWED_EXTENSIONS) {
            if (allowed.equalsIgnoreCase(extension)) {
                return;
            }
        }
        throw new FileProcessException("不支持的文件类型: " + extension);
    }

    /**
     * 构建完整文件路径
     */
    private static Path buildFilePath(String baseDir, String subDir, String filename) {
        return Paths.get(
                baseDir,
                subDir,
                getDateDirectory(),
                generateUniqueFilename(filename)
        );
    }

    /**
     * 创建目录（如果不存在）
     */
    private static void createDirectories(Path dirPath) {
        try {
            if (!Files.exists(dirPath)) {
                Files.createDirectories(dirPath);
            }
        } catch (IOException e) {
            throw new FileProcessException("目录创建失败: " + dirPath);
        }
    }
}