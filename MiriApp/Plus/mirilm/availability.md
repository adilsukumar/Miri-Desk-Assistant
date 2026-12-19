# MiriLM hosting options

The private ZeroGPU Space serves the adapter on demand. A successful build or an open web page does not reserve a GPU. Keep a local copy of the base revision and adapter for recovery. Never put the private adapter or a provider credential into the public repository.

| Option | Availability and limits |
| --- | --- |
| [Hugging Face ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu) | Free accounts get five GPU minutes per day with a queue. Reserve it for interactive trials. |
| [Hugging Face CPU Basic](https://huggingface.co/docs/hub/spaces-gpus) | Free CPU Spaces sleep after 48 hours without activity. The current GPU app needs a separate CPU runtime to use this option. |
| [Oracle Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) | The Arm allowance of 1,500 OCPU hours and 9,000 GB hours per month can cover 2 OCPUs and 12 GB for 744 hours. Capacity varies and idle instances can be reclaimed. A quantized CPU build needs its own latency test. No VM was provisioned. |
| [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) | The free allowance is 10,000 neurons daily. A managed route is subject to model support and quotas. This does not establish compatibility with the private adapter. |

For continuous access under your own control, an already powered computer can serve a quantized model on a private network. This still requires power, cooling and uptime. An ESP32 can send requests and render replies. It cannot hold this 4B model. For the existing assistant, keep Adil API as the primary route and local recall and commands available during outages. No failover should transmit vault passages to an additional provider without permission. No paid resources, new accounts or artificial keep-alive traffic are required for this setup.
