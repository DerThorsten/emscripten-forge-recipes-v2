# r-gert

## Changes

- **r-gert**: ships the licenses of the static libraries it is linked with
  (`license_file`).
- **r-gert**: `r-openssl >=2.0.3,<3` in `host`. The spec had no upper limit,
  so the pin did not apply and the build took `r-openssl 3.0.0`, which is
  still on the channel although the recipe went back to 2.6.0; lazy loading
  then failed with "no such symbol R_kem_decapsulate". The limit can go when
  the 3.0.0 builds are deleted from the channel.
