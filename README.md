# Code-to-CAD

Project học thiết kế CAD bằng code với Python và [build123d](https://build123d.readthedocs.io/).
Hai script tạo ra các vật thể in 3D với kích thước và số ngăn có thể tùy chỉnh.

## Nội dung

- `organizer.py`: hộp đựng đồ nhiều ngăn, có đáy, thành ngoài và bo góc đứng.
- `planter.py`: khay trồng cây nhiều ngăn, có đáy và lỗ thoát nước.
- `output/`: thư mục chứa file STL sau khi chạy script.

## Yêu cầu

- Python 3.10 trở lên
- build123d

## Cài đặt

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install build123d
```

Trên Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install build123d
```

## Chạy project

```bash
python organizer.py
python planter.py
```

File kết quả mặc định:

- `output/organizer_150x90x45_4x2.stl`
- `output/planter_120x80x35_3.stl`

## Thay đổi kích thước

Mở file tương ứng và chỉnh tham số trong hàm `main()`:

```python
params = OrganizerParams(
    width=150.0,
    depth=90.0,
    height=45.0,
    wall_thickness=2.0,
    cols=4,
    rows=2,
    corner_radius=5.0,
)
```

Hoặc với khay trồng cây:

```python
params = PlanterParams(
    width=120.0,
    depth=80.0,
    height=35.0,
    wall_thickness=2.0,
    compartments=3,
    drain_radius=2.5,
    drain_holes_per_compartment=2,
)
```

Đơn vị kích thước trong toàn bộ project là milimet (mm).

## Cấu trúc code

Mỗi script đều được tổ chức theo cùng một quy ước:

1. `...Params`: lưu các tham số thiết kế.
2. `validate_params(...)`: kiểm tra tham số đầu vào.
3. `build_...(...)`: tạo geometry bằng build123d.
4. `main()`: tạo thư mục `output`, xuất STL và in kết quả.