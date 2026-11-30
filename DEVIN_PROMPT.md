# 发给 Devin AI 的实验指令（直接复制粘贴）

请完成这个参数化 3D 法兰盘生成器仓库中未实现的功能，并确保所有测试通过：

1. 在 `src/flange_generator.py` 中补全 `create_flange(spec)`：
   - 基于 `create_solid_ring(spec)`，使用布尔差集在 `bolt_circle_radius` 圆周上均匀挖出 `num_bolts` 个半径为 `bolt_hole_radius` 的通孔。
   - 确保生成的 3D 网格保持水密（`is_watertight == True`）且体积计算准确。
2. 在 `src/flange_generator.py` 中补全 `validate_wall_thickness(spec, min_wall)`：
   - 校验螺栓孔内侧与内径之间、外侧与外径之间的最小径向壁厚是否均大于等于 `min_wall`。
3. 运行 `pytest -v` 验证所有 4 个测试用例全部通过，最后创建一个清晰的 Pull Request。
