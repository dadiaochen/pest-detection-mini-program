package com.example.pests.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

// src/main/java/com/example/pests/dto/LoginRequest.java
@Data // 自动生成 getter/setter
public class LoginRequest {
    @NotBlank(message = "用户名不能为空")
    private String username; // 确保字段存在

    @NotBlank(message = "密码不能为空")
    private String password;
}