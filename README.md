# PackageCompany

A small FastAPI service that estimates the number of shipping boxes required for a list of packages.

Install dependencies:

pip install -r requirements.txt

## Run

From the project root:

uvicorn app.main:app --reload


Open Swagger UI at http://127.0.0.1:8000/docs.

## Test

pytest -v


## API

`POST /api/packing/calculate`

Example request:

json
[
  {"id": 123, "width": 10, "height": 10, "length": 10, "weight": 5},
  {"id": 125, "width": 5, "height": 5, "length": 10, "weight": 10}
]


Example response :

json
{
  "boxes_required": 1,
  "box_assignments": [
    {
      "box_number": 1,
      "box_type": "A",
      "package_ids": [123, 125],
      "total_weight": 15,
      "placements": []
    }
  ]
}
