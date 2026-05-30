package com.example.inventory.controller;

import java.util.List;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.example.inventory.model.InventoryItem;
import com.example.inventory.service.InventoryItemService;

import jakarta.validation.Valid;

@RestController
@CrossOrigin(origins = "*")
@RequestMapping("/api/items")
public class InventoryItemController {

  private final InventoryItemService service;

  public InventoryItemController(InventoryItemService service) {
    this.service = service;
  }

  @GetMapping
  public List<InventoryItem> list(
      @RequestParam(required = false) String keyword,
      @RequestParam(defaultValue = "false") boolean lowStockOnly) {
    return service.findAll(keyword, lowStockOnly);
  }

  @GetMapping("/{id}")
  public InventoryItem detail(@PathVariable Long id) {
    return service.findById(id);
  }

  @PostMapping
  @ResponseStatus(HttpStatus.CREATED)
  public InventoryItem create(@Valid @RequestBody InventoryItem item) {
    return service.create(item);
  }

  @PutMapping("/{id}")
  public InventoryItem update(@PathVariable Long id, @Valid @RequestBody InventoryItem item) {
    return service.update(id, item);
  }

  @DeleteMapping("/{id}")
  @ResponseStatus(HttpStatus.NO_CONTENT)
  public void delete(@PathVariable Long id) {
    service.delete(id);
  }

  @ExceptionHandler(IllegalArgumentException.class)
  @ResponseStatus(HttpStatus.NOT_FOUND)
  public Map<String, String> handleNotFound(IllegalArgumentException exception) {
    return Map.of("message", exception.getMessage());
  }

  @ExceptionHandler(MethodArgumentNotValidException.class)
  @ResponseStatus(HttpStatus.BAD_REQUEST)
  public Map<String, String> handleValidation(MethodArgumentNotValidException exception) {
    FieldError error = exception.getBindingResult().getFieldErrors().get(0);
    return Map.of("message", error.getDefaultMessage());
  }
}
