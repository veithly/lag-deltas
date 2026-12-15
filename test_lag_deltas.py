from itertools import product
from random import Random
from unittest import TestCase

from lag_deltas import LagWindow, Profile


class TestLagWindow(TestCase):
    def verify(self, stream, width, lags, base, changes):
        window = LagWindow(width, lags)
        data = []
        self.assertEqual(window.snapshot().count, 0)
        for x in stream:
            data = (data + [x])[-width:]
            window.push(x)
            snap = window.snapshot()
            ref = tuple((k, sum(a*b for a,b in zip(data, data[k:])))
                        for k in sorted(set(lags)))
            self.assertEqual(snap, Profile(len(data), sum(data), sum(t*t for t in data), ref))
            val = sum(a*b*(base + changes.get(abs(i-j), 0))
                      for i,a in enumerate(data) for j,b in enumerate(data) if i != j)
            self.assertEqual(snap.quadratic(base, changes), val)

    def test_exhaustive(self):
        for n in range(1,6):
            for stream in product([-1,0,1], repeat=6):
                self.verify(stream,n,range(1,n),-3,{k:(-1)**k*k for k in range(1,n)})

    def test_seeded(self):
        rng = Random(78261)
        for _ in range(320):
            width = rng.randint(2,24)
            lags = [rng.randrange(1,width) for _ in range(rng.randint(0,width))]
            changes = {k:rng.randint(-50,50) for k in lags if rng.getrandbits(1)}
            stream = [rng.randrange(-50000,50001) for _ in range(60)]
            self.verify(stream,width,lags,rng.randint(-10,10),changes)

    def test_big_ints(self):
        x = (1<<4096)+23
        self.verify([x,-x,x,x+1,-2*x,0,x],3,[1,2,1],x,{1:-x})

    def test_snapshot(self):
        w = LagWindow(3, iter([2,1,1]))
        for x in [2,-1,4]: w.push(x)
        old = w.snapshot()
        w.push(3)
        self.assertEqual(old,Profile(3,5,21,((1,-6),(2,8))))
        self.assertEqual(w.snapshot(),Profile(3,6,26,((1,8),(2,-3))))
        with self.assertRaises(AttributeError): old.total = 0

    def test_rejection(self):
        for n,lags in [(0,[]),(-1,[]),(1,[1]),(2,[0]),(2,[-1]),(2,[2])]:
            with self.assertRaises(ValueError): LagWindow(n,lags)
        for n,lags in [(True,[]),(2.0,[]),(2,[True]),(3,[1.5])]:
            with self.assertRaises(TypeError): LagWindow(n,lags)
        w = LagWindow(4,[1])
        w.push(2)
        old=w.snapshot()
        for x in [False,2.0,"42",None]:
            with self.assertRaises(TypeError): w.push(x)
        self.assertEqual(old,w.snapshot())
        with self.assertRaises(KeyError): old.quadratic(3,{2:1})
        with self.assertRaises(TypeError): old.quadratic(3,{True:1})
        with self.assertRaises(TypeError): old.quadratic(3,{1:2.0})
        with self.assertRaises(TypeError): old.quadratic(None,{})
