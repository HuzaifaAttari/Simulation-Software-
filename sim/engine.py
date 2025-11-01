# sim/engine.py
import simpy
import random
import statistics

def default_interarrival(exp_rate):
    return random.expovariate(exp_rate)

def default_service(exp_rate):
    return random.expovariate(exp_rate)

class PassportSim:
    def __init__(self, env, servers=1, arrival_rate=1.0, service_rate=1.0,
                 max_customers=None, sim_time=None,
                 arrival_generator=None, service_generator=None, seed=None):
        if seed is not None:
            random.seed(seed)
        self.env = env
        self.servers = simpy.Resource(env, capacity=servers)
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.max_customers = max_customers
        self.sim_time = sim_time
        self.arrival_generator = arrival_generator or (lambda: default_interarrival(arrival_rate))
        self.service_generator = service_generator or (lambda: default_service(service_rate))
        self.log = []  # will store dicts for each customer
        self._cust_id = 0

    def arrival_process(self):
        while True:
            if self.max_customers and self._cust_id >= self.max_customers:
                break
            inter = self.arrival_generator()
            yield self.env.timeout(inter)
            self._cust_id += 1
            cid = f"C{self._cust_id}"
            self.env.process(self.handle_customer(cid))

    def handle_customer(self, cid):
        arrival = self.env.now
        with self.servers.request() as req:
            req_time = self.env.now
            yield req
            start = self.env.now
            wait = start - arrival
            service_time = self.service_generator()
            yield self.env.timeout(service_time)
            end = self.env.now
            # server_id not directly exposed by Resource; store None or index if using PriorityResource + custom servers
            self.log.append({
                "id": cid,
                "arrival": arrival,
                "start": start,
                "end": end,
                "service": service_time,
                "wait": wait
            })

    def run(self):
        # start generator
        self.env.process(self.arrival_process())
        if self.sim_time:
            self.env.run(until=self.sim_time)
        else:
            # run until max_customers served; crude: loop until enough logged
            while (not self.max_customers) or (len(self.log) < self.max_customers):
                self.env.step()
        return self.log
