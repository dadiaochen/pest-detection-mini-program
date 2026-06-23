// src/main/java/com/example/pests/dto/UpdateUserRequest.java
package com.example.pests.dto;

import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class UpdateUserRequest {
    @Size(min = 2, max = 20, message = "用户名长度需在2-20字符之间")
    private String username;

    @Size(min = 6, max = 20, message = "密码长度需在6-20字符之间")
    private String password;

    private String avatar;
}