# 橡塑五金商品管理

一个基于 Spring Boot + MyBatis + MySQL 的商品管理系统，适合记录橡塑制品、五金配件、密封件、工具耗材等库存资料。

## 功能

- 商品名称、类别、规格型号、数量、单价、存放位置、图片、备注管理
- 新增、编辑、删除商品
- 搜索名称、类别、规格、位置和备注
- 低库存筛选，默认阈值为 10
- 自动统计商品种类、库存总数、库存金额和低库存数量
- 后端 REST API 读写 MySQL 数据库

## MySQL 准备

先确认 MySQL 已启动，并创建数据库：

```sql
CREATE DATABASE inventory DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

默认连接配置：

- Host：`localhost`
- Port：`3306`
- Database：`inventory`
- Username：`root`
- Password：通过环境变量 `MYSQL_PASSWORD` 提供，默认可为空

## 启动

PowerShell：

```powershell
$env:MYSQL_PASSWORD="你的密码"
mvn spring-boot:run
```

如果本机 `root` 没有密码，可以直接运行：

```powershell
mvn spring-boot:run
```

启动后访问：

- 页面：http://localhost:8080/index.html
- 接口：http://localhost:8080/api/items
