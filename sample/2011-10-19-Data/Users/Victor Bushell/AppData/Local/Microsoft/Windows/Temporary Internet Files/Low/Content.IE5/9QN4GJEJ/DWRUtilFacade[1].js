
function DWRUtilFacade() { }
DWRUtilFacade._path = '/tourist/dwr';

DWRUtilFacade.getMonthYearsList = function(p0, callback) {
    DWREngine._execute(DWRUtilFacade._path, 'DWRUtilFacade', 'getMonthYearsList', p0, callback);
}

DWRUtilFacade.getSailingRouteDatesList = function(p0, p1, callback) {
    DWREngine._execute(DWRUtilFacade._path, 'DWRUtilFacade', 'getSailingRouteDatesList', p0, p1, callback);
}

DWRUtilFacade.getCurrentDateWithInterval = function(callback) {
    DWREngine._execute(DWRUtilFacade._path, 'DWRUtilFacade', 'getCurrentDateWithInterval', callback);
}
