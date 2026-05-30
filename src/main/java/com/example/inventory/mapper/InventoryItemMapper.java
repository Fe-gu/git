package com.example.inventory.mapper;

import java.util.List;

import org.apache.ibatis.annotations.Param;

import com.example.inventory.model.InventoryItem;

public interface InventoryItemMapper {

  List<InventoryItem> findAll(
      @Param("keyword") String keyword,
      @Param("lowStockOnly") Boolean lowStockOnly,
      @Param("lowStockLimit") int lowStockLimit);

  InventoryItem findById(Long id);

  int insert(InventoryItem item);

  int update(InventoryItem item);

  int deleteById(Long id);
}
