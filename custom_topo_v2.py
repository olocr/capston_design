from mininet.topo import Topo

class FivePathTopo(Topo):
    def build(self):
        h1 = self.addHost('h1', ip='10.0.0.1/24')
        h2 = self.addHost('h2', ip='10.0.0.2/24')
        
        s1 = self.addSwitch('s1', dpid='0000000000000001')
        s2 = self.addSwitch('s2', dpid='0000000000000002')
        s3 = self.addSwitch('s3', dpid='0000000000000003')
        s4 = self.addSwitch('s4', dpid='0000000000000004')
        s5 = self.addSwitch('s5', dpid='0000000000000005')
        
        # 호스트 연결 (제한 없음)
        self.addLink(h1, s1, bw=1000, delay='0ms')
        self.addLink(s5, h2, bw=1000, delay='0ms')
        
        # s2 경로: 저지연, 중간 대역폭
        self.addLink(s1, s2, bw=50, delay='1ms')
        self.addLink(s2, s5, bw=50, delay='1ms')
        
        # s3 경로: 균형
        self.addLink(s1, s3, bw=70, delay='5ms')
        self.addLink(s3, s5, bw=70, delay='5ms')
        
        # s4 경로: 고대역폭, 고지연
        self.addLink(s1, s4, bw=100, delay='10ms')
        self.addLink(s4, s5, bw=100, delay='10ms')

topos = {'fivepath': (lambda: FivePathTopo())}
