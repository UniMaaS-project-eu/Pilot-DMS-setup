# Add \<pilot> connectorcp to Keycloak
- To initiate the central platform, first add the connectorcp client for a pilot to Keycloak.
## Example
- To add the connectorcp client for the Adient pilot, put the following `did` in Keycloak, following the instructions from `ed-node/tests/keycloak/README.md`
```
did:web:edc-proxy-adient-connectorcp%3A80:connectorcp
```

# To deploy
- Run the following command in the root directory of this repository:
```sh
./deploy_pilot_cp.sh <command> <pilot_env-file>
```
- Where `<command>` can be one of the following:
  - `up` - to start the pilot deployment
  - `down` - to stop the pilot deployment

## Example
```sh
./deploy_pilot_cp.sh up .pilot-env/adient-cp-env.env
```
- This will deploy the pilot with the configuration specified in the `adient-cp-env.env` file.
```sh
./deploy_pilot_cp.sh down .pilot-env/adient-cp-env.env
```
- This will perform a `docker compose down` on the pilot