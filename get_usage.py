import datetime
import pyemvue
from pyemvue.enums import Scale, Unit
import os
from dotenv import load_dotenv
import pytz

load_dotenv()
usage_threshold_percent=int(os.environ["USAGE_THRESHOLD_PERCENT"])
usage_threshold_kwh=int(os.environ["USAGE_THRESHOLD_KWH"])
monitor_name = os.environ["MONITOR_NAME"]
def trans_name(nm):
    if nm==monitor_name:
        return "Total"
    if nm=="Balance":
        return "Unmonitored"
    return nm

vue = pyemvue.PyEmVue()
vue.login(username=os.environ["EMPORIA_USERNAME"], password=os.environ["EMPORIA_PASSWORD"], 
          token_storage_file='.emporia_tokens')

devices = vue.get_devices()
#list of devices - I think contains your monitor name and also the smart plugs or something.
# ours should be 0, but we'll look it up.
device = [d for d in devices if d.device_name==monitor_name][0]
device_gids = []
#store the gids and names 
info = {}
device_gids.append(device.device_gid)
info[device.device_gid] = device

usage_dict = vue.get_device_list_usage(deviceGids=device_gids, instant=None, scale=Scale.DAY.value, unit=Unit.KWH.value )
total=0.0
unmonitored=0.0
high_usage={} #dictionary
tz=pytz.timezone('US/Eastern')
days_ago=1 #0 is today
yest_end = datetime.datetime.now(tz).replace(hour=0,minute=0,second=0,microsecond=0)
yest_start= yest_end -datetime.timedelta(days=days_ago)
yest_end = yest_end - datetime.timedelta(minutes=1, days=(days_ago-1))

for gid, device in usage_dict.items():
    for channelnum, channel in device.channels.items():
        name = channel.name
        if name=='Balance':
            high_usage["Unmonitored"]={'kwh':unmonitored, 'pct':unmonitored/total*100}
            break
        usage_over_time, start_time = vue.get_chart_usage(
            channel,
            yest_start, yest_end,
            scale=Scale.HOUR.value, unit=Unit.KWH.value)
        if name == 'Main':
            name = info[gid].device_name
        name = trans_name(name)

        usage=sum(usage_over_time)
        if name=="Total":
            total=usage
            unmonitored=usage
        else:
            unmonitored-=usage
        pct_use = usage/total*100.0

        if pct_use > usage_threshold_percent and usage>usage_threshold_kwh and name!="Total":
            if name in high_usage.keys():
                usage+=high_usage[name]["kwh"]
                pct_use=usage/total*100.0
            high_usage[name]={'kwh':usage, 'pct':pct_use}
col = max(len(nm) for nm in [*high_usage.keys(), "Total"])
print(f'{"Total":<{col}} {total:6.2f} kwh')
for nm, itm in sorted(high_usage.items(), key=lambda x: x[1]["pct"], reverse=True):
    print(f'{nm:<{col}} {itm["kwh"]:6.2f} kwh {itm["pct"]:3.0f}%')