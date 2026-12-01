# File 5 – MODIFY `modules/fundamental/src/advisory/endpoints/mod.rs`

Register the new handler module and route, following the existing
`Router::new().route("/path", get(handler))` chain.

```diff
 mod get;
 mod list;
+mod severity_summary;

 pub fn router(/* existing params */) -> Router</* existing state */> {
     Router::new()
         .route("/api/v2/advisory", get(list::list))
         .route("/api/v2/advisory/{id}", get(get::get))
+        .route("/api/v2/sbom/{id}/advisory-summary", get(severity_summary::get))
         // existing .with_state(...) / caching layers unchanged
 }
```

If the module also registers handlers in a utoipa `OpenApi` derive
(`paths(list::list, get::get)`), add `severity_summary::get` and
`components(schemas(SeveritySummary))` there too.

## Flag (cross-section reference)
The path lives in the SBOM namespace while the registration is in the advisory module.
This works only if the advisory router is merged at the root with absolute paths (as the
sketch above assumes). If Step 4 shows the advisory router is `nest("/api/v2/advisory", ...)`,
stop and ask the user whether to register the route in `sbom/endpoints/mod.rs`
(out of the listed scope) instead. `server/src/main.rs` is not modified.
