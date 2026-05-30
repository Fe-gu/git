package com.example.inventory.service;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import com.example.inventory.mapper.InventoryItemMapper;
import com.example.inventory.model.InventoryItem;

@Service
public class InventoryItemService {

  private static final int LOW_STOCK_LIMIT = 10;

  private final InventoryItemMapper mapper;

  public InventoryItemService(InventoryItemMapper mapper) {
    this.mapper = mapper;
  }

  public List<InventoryItem> findAll(String keyword, boolean lowStockOnly) {
    String normalizedKeyword = StringUtils.hasText(keyword) ? keyword.trim() : null;
    return mapper.findAll(normalizedKeyword, lowStockOnly, LOW_STOCK_LIMIT);
  }

  public InventoryItem findById(Long id) {
    InventoryItem item = mapper.findById(id);
    if (item == null) {
      throw new IllegalArgumentException("商品不存在");
    }
    return item;
  }

  @Transactional
  public InventoryItem create(InventoryItem item) {
    mapper.insert(item);
    return findById(item.getId());
  }

  @Transactional
  public InventoryItem update(Long id, InventoryItem item) {
    item.setId(id);
    int updated = mapper.update(item);
    if (updated == 0) {
      throw new IllegalArgumentException("商品不存在");
    }
    return findById(id);
  }

  @Transactional
  public void delete(Long id) {
    int deleted = mapper.deleteById(id);
    if (deleted == 0) {
      throw new IllegalArgumentException("商品不存在");
    }
  }
}
