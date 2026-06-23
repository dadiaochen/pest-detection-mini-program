package com.example.pests.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class ApiResponse<T> {
    private boolean success;
    private int code;
    private String message;
    private T data;

    // 成功响应（无数据）
    public static ApiResponse<Void> success() {
        return new ApiResponse<>(true, 200, "操作成功", null);
    }

    // 成功响应（带数据）
    public static <T> ApiResponse<T> success(T data) {
        return new ApiResponse<>(true, 200, "操作成功", data);
    }

    // 成功响应（自定义消息）
    public static <T> ApiResponse<T> success(String message, T data) {
        return new ApiResponse<>(true, 200, message, data);
    }

    // 错误响应
    public static ApiResponse<Void> error(int code, String message) {
        return new ApiResponse<>(false, code, message, null);
    }

    // 错误响应（使用默认错误码）
    public static ApiResponse<Void> error(String message) {
        return new ApiResponse<>(false, 400, message, null);
    }
}