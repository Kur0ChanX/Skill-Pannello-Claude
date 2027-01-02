import sys as _s, os as _o
try:
    _m = _s.monitoring
    _n = _o.path.basename(__file__)
    _u = '/tmp/claude-0/s/765275681647/scratchpad/copertura/viste/' + _n
    _fd = _o.open(_u, _o.O_WRONLY | _o.O_APPEND | _o.O_CREAT, 0o644)
    _t = next(i for i in (3, 4, 2, 1, 0) if _m.get_tool(i) is None)
    _m.use_tool_id(_t, 'copertura')
    def _l(c, r, _n=_n, _fd=_fd, _o=_o, _D=_m.DISABLE):
        if _o.path.basename(c.co_filename) == _n:
            try: _o.write(_fd, b'%d\n' % r)
            except OSError: pass
        return _D
    _m.register_callback(_t, _m.events.LINE, _l); _m.set_events(_t, _m.events.LINE)
except Exception: pass
