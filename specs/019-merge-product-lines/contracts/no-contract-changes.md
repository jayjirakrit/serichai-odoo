# Contracts: none

`requireContracts` is true, but this feature adds or changes no interface between areas. All code stays in area `backend` (`serichai-odoo/`);
area `frontend` is not touched and no JavaScript or RPC is involved. The model, its ACL, the task-form tab and `action_open_catalog`
keep the interface of `specs/017-task-product-lines/contracts/` (history), now provided by `serichai_product_catalog`.
