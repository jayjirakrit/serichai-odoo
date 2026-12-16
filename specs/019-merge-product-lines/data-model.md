# Data Model: Merge Product Lines into the Catalog

No schema change. Model `project.task.product.line`, table `project_task_product_line` and the O2M `project.task.product_line_ids` are exactly as in `specs/017-task-product-lines/data-model.md` (fields `task_id` cascade, `product_id`, `quantity` default 1.0 CHECK >= 0, `product_uom_id` related readonly).
Only the owning module changes: the Catalog now declares the model, one ACL line (`access_project_task_product_line_user`) and the view (`project_task_view_form`), with the same names. No data handover (nothing exists in production).
