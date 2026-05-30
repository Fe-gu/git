package com.example.inventory.model;

import java.math.BigDecimal;
import java.time.LocalDateTime;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public class InventoryItem {

  private Long id;

  @NotBlank(message = "商品名称不能为空")
  @Size(max = 120, message = "商品名称不能超过 120 个字符")
  private String name;

  @NotBlank(message = "类别不能为空")
  @Size(max = 50, message = "类别不能超过 50 个字符")
  private String category;

  @Size(max = 120, message = "规格型号不能超过 120 个字符")
  private String spec;

  @NotNull(message = "数量不能为空")
  @Min(value = 0, message = "数量不能小于 0")
  private Integer quantity;

  @NotNull(message = "单价不能为空")
  @DecimalMin(value = "0.00", message = "单价不能小于 0")
  private BigDecimal price;

  @NotBlank(message = "存放位置不能为空")
  @Size(max = 160, message = "存放位置不能超过 160 个字符")
  private String location;

  private String image;

  @Size(max = 500, message = "备注不能超过 500 个字符")
  private String notes;

  private LocalDateTime createdAt;
  private LocalDateTime updatedAt;

  public Long getId() {
    return id;
  }

  public void setId(Long id) {
    this.id = id;
  }

  public String getName() {
    return name;
  }

  public void setName(String name) {
    this.name = name;
  }

  public String getCategory() {
    return category;
  }

  public void setCategory(String category) {
    this.category = category;
  }

  public String getSpec() {
    return spec;
  }

  public void setSpec(String spec) {
    this.spec = spec;
  }

  public Integer getQuantity() {
    return quantity;
  }

  public void setQuantity(Integer quantity) {
    this.quantity = quantity;
  }

  public BigDecimal getPrice() {
    return price;
  }

  public void setPrice(BigDecimal price) {
    this.price = price;
  }

  public String getLocation() {
    return location;
  }

  public void setLocation(String location) {
    this.location = location;
  }

  public String getImage() {
    return image;
  }

  public void setImage(String image) {
    this.image = image;
  }

  public String getNotes() {
    return notes;
  }

  public void setNotes(String notes) {
    this.notes = notes;
  }

  public LocalDateTime getCreatedAt() {
    return createdAt;
  }

  public void setCreatedAt(LocalDateTime createdAt) {
    this.createdAt = createdAt;
  }

  public LocalDateTime getUpdatedAt() {
    return updatedAt;
  }

  public void setUpdatedAt(LocalDateTime updatedAt) {
    this.updatedAt = updatedAt;
  }
}
